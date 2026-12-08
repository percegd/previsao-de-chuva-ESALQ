# -*- coding: utf-8 -*-
"""
Analise V2 - LEB5052 ESALQ/USP
Previsao probabilistica de chuva (dia t+1) para suspensao preventiva da irrigacao.

Correcoes em relacao a V1 (revisao do Prof. Roberto Fray da Silva, 07/12/2026):
1. Sem forward-fill: linhas com precipitacao/temperatura ausente na janela de
   variaveis ou no alvo sao excluidas (a V1 preenchia lacunas de ate 184 dias
   e construa o alvo sobre valores imputados, inflando a persistencia).
2. Grade calendario completa ano x dia-do-ano (365 dias/ano; 29/02 ausente na
   base; 1972 nao tinha o dia 32) para lags nao saltarem dias.
3. Mes real derivado do dia do ano (a V1 usava blocos de 30 dias).
4. Baselines probabilisticos justos: climatologia mensal e cadeia de Markov
   de 1a ordem (persistencia probabilistica), com calibracao de limiar igual
   para todos os modelos probabilisticos.
5. Calibracao de probabilidade (Brier + curva de confiabilidade), PR-AUC e
   IC bootstrap da ROC-AUC.
6. Sensibilidade a hiperparametros (3 hiperparametros x 3 valores, na validacao).
7. Modelos por estacao (chuvosa out-mar / seca abr-set) vs. modelo global.
8. ACF/PACF, EDA (serie anual, climatologia mensal, distribuicao, boxplot).
9. Erros por mes e por duracao do veranico antecedente (impacto na decisao).
10. Importancia por permutacao do Random Forest e do HistGradientBoosting.
"""
import json
import os
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.preprocessing import StandardScaler
from statsmodels.tsa.stattools import acf, pacf

plt.rcParams.update({"font.size": 10, "figure.titlesize": 11})
OUT = "resultados_v2"
os.makedirs(OUT, exist_ok=True)
RNG = 42

FEATURES = [
    "precip_t", "temp_t", "mes", "dia_do_ano",
    "precip_lag1", "precip_lag2", "precip_lag3", "precip_lag7",
    "temp_lag1", "temp_lag2", "precip_acum7", "temp_media3",
]
DIAS_MES = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]  # calendario sem 29/02
CUM_MES = np.cumsum([0] + DIAS_MES)


def mes_do_dia(dia):
    # CUM_MES[m] = ultimo dia do ano do mes m; side="left" mantem o dia de
    # fechamento no proprio mes (31 -> jan, 365 -> dez)
    return int(np.searchsorted(CUM_MES, dia, side="left"))


def carregar():
    df = pd.read_csv("Dados_chuva_esalq.csv", encoding="utf-8-sig")
    df.columns = ["dia_do_ano", "ano", "precip_raw", "temp_raw"]
    for raw, col in [("precip_raw", "precip"), ("temp_raw", "temp")]:
        df[col] = pd.to_numeric(
            df[raw].astype(str).str.replace(",", "."), errors="coerce"
        )
    # Grade completa: insere dias ausentes como NaN (ex.: dia 32 de 1972)
    grade = pd.MultiIndex.from_product(
        [range(1917, 2025), range(1, 366)], names=["ano", "dia_do_ano"]
    )
    df = df.set_index(["ano", "dia_do_ano"]).reindex(grade).reset_index()
    df = df[~((df.ano == 2024) & (df.dia_do_ano > 120))].copy()  # base vai ate 30/04/2024
    df = df.sort_values(["ano", "dia_do_ano"]).reset_index(drop=True)
    df["mes"] = df.dia_do_ano.map(mes_do_dia)

    # QC: pico isolado de temperatura (salto >=10C vs. vizinhos) -> ausente
    pico = ((df.temp - df.temp.shift(1)).abs() >= 10) & (
        (df.temp - df.temp.shift(-1)).abs() >= 10
    )
    df.loc[pico, "temp"] = np.nan
    info = {
        "registros_grade": int(len(df)),
        "precip_ausentes": int(df.precip.isna().sum()),
        "temp_ausentes": int(df.temp.isna().sum()),
        "picos_temp_removidos": int(pico.sum()),
    }
    return df, info


def preparar(df):
    d = df.copy()
    d["precip_t"] = d.precip
    d["temp_t"] = d.temp
    d["alvo_precip"] = d.precip.shift(-1)          # chuva observada em t+1
    d["chuva_t1"] = (d.alvo_precip >= 0.1).astype(float)
    d.loc[d.alvo_precip.isna(), "chuva_t1"] = np.nan
    for lag in (1, 2, 3, 7):
        d[f"precip_lag{lag}"] = d.precip.shift(lag)
    for lag in (1, 2):
        d[f"temp_lag{lag}"] = d.temp.shift(lag)
    # Janelas moveis exigem todos os dias observados (min_periods = janela)
    d["precip_acum7"] = d.precip.rolling(7).sum()
    d["temp_media3"] = d.temp.rolling(3).mean()
    # Duracao do veranico ate t (dias consecutivos sem chuva >=0,1mm, incl. t)
    seco = (d.precip < 0.1).where(d.precip.notna())
    veranico, atual = [], 0
    for v in seco:
        if pd.isna(v):
            atual = np.nan
            veranico.append(np.nan)
            atual = 0
        elif v:
            atual = (0 if pd.isna(atual) else atual) + 1
            veranico.append(atual)
        else:
            atual = 0
            veranico.append(0)
    d["veranico"] = veranico
    d["estacao"] = np.where(d.mes.isin([10, 11, 12, 1, 2, 3]), "chuvosa", "seca")
    completo = d.dropna(subset=FEATURES + ["chuva_t1"]).copy()
    completo["chuva_t1"] = completo.chuva_t1.astype(int)
    return d, completo


def metricas(y, prob, limiar=0.50):
    pred = (prob >= limiar).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, pred).ravel()
    return {
        "roc_auc": roc_auc_score(y, prob),
        "pr_auc": average_precision_score(y, prob),
        "brier": brier_score_loss(y, np.clip(prob, 0, 1)),
        "acuracia": accuracy_score(y, pred),
        "sensibilidade": recall_score(y, pred, zero_division=0),
        "precisao": precision_score(y, pred, zero_division=0),
        "f1": f1_score(y, pred, zero_division=0),
        "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp),
    }


def melhor_limiar(y, prob):
    """Limiar que maximiza o F1 (grade 0,20-0,60), escolhido so na validacao."""
    grade = np.arange(0.20, 0.601, 0.01)
    f1s = [f1_score(y, (prob >= t).astype(int), zero_division=0) for t in grade]
    i = int(np.argmax(f1s))
    return float(grade[i]), float(f1s[i])


def ajustar_modelos(Xtr, ytr, Xte):
    """Retorna dict nome -> (prob_teste, modelo_ou_None, tempo_s)."""
    saida = {}
    t0 = time.time()
    dum = DummyClassifier(strategy="most_frequent").fit(Xtr, ytr)
    saida["Majoritario"] = (dum.predict_proba(Xte)[:, 1], dum, time.time() - t0)

    # Persistencia deterministica (repete ocorrencia de t) - sem probabilidade
    saida["Persistencia"] = (
        (Xte["precip_t"] >= 0.1).astype(float).values, None, 0.0)

    scaler = StandardScaler().fit(Xtr)
    t0 = time.time()
    lr = LogisticRegression(max_iter=1000, random_state=RNG).fit(
        scaler.transform(Xtr), ytr)
    saida["Regressao Logistica"] = (
        lr.predict_proba(scaler.transform(Xte))[:, 1], lr, time.time() - t0)

    t0 = time.time()
    rf = RandomForestClassifier(
        n_estimators=300, max_depth=12, random_state=RNG, n_jobs=-1).fit(Xtr, ytr)
    saida["Random Forest"] = (rf.predict_proba(Xte)[:, 1], rf, time.time() - t0)

    t0 = time.time()
    hgb = HistGradientBoostingClassifier(
        max_iter=300, max_depth=8, learning_rate=0.05, random_state=RNG).fit(Xtr, ytr)
    saida["HistGradientBoosting"] = (hgb.predict_proba(Xte)[:, 1], hgb, time.time() - t0)
    return saida


def baselines_probabilisticos(d_completo, masc_tr, masc_te):
    """Climatologia mensal e Markov 1a ordem por mes, estimados so no treino."""
    tr, te = d_completo[masc_tr], d_completo[masc_te]
    clim = tr.groupby("mes").chuva_t1.mean()
    p_clim = te.mes.map(clim).values
    tr2 = tr.assign(choveu_t=(tr.precip_t >= 0.1).astype(int))
    markov = tr2.groupby(["mes", "choveu_t"]).chuva_t1.mean()
    p_mk = np.array([
        markov.loc[(m, int(p >= 0.1))] for m, p in zip(te.mes, te.precip_t)
    ])
    return {"Climatologia mensal": p_clim, "Markov (persist. probabilistica)": p_mk}


def auc_rapida(y, s):
    ordem = np.argsort(s)
    ranks = np.empty(len(s), dtype=float)
    ranks[ordem] = np.arange(1, len(s) + 1)
    # empates: rank medio
    s_ord = s[ordem]
    i = 0
    r_ord = ranks[ordem]
    while i < len(s):
        j = i
        while j + 1 < len(s) and s_ord[j + 1] == s_ord[i]:
            j += 1
        if j > i:
            r_ord[i:j + 1] = r_ord[i:j + 1].mean()
        i = j + 1
    ranks[ordem] = r_ord
    n1, n0 = y.sum(), len(y) - y.sum()
    return (ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def bootstrap_auc(y, probs, n=2000):
    rng = np.random.default_rng(RNG)
    y = np.asarray(y)
    res = {k: [] for k in probs}
    idx_all = np.arange(len(y))
    for _ in range(n):
        idx = rng.choice(idx_all, len(y), replace=True)
        if y[idx].sum() in (0, len(y)):
            continue
        for k, p in probs.items():
            res[k].append(auc_rapida(y[idx], np.asarray(p)[idx]))
    saida = {}
    for k, v in res.items():
        v = np.array(v)
        saida[k] = {"ic95": [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))],
                    "media": float(v.mean())}
    # diferenca RF - HGB pareada
    if "Random Forest" in res and "HistGradientBoosting" in res:
        dif = np.array(res["Random Forest"]) - np.array(res["HistGradientBoosting"])
        saida["dif_RF_menos_HGB"] = {
            "media": float(dif.mean()),
            "ic95": [float(np.percentile(dif, 2.5)), float(np.percentile(dif, 97.5))],
            "p_dif_maior_0": float((dif > 0).mean()),
        }
    return saida


def figuras_eda(df, d_completo):
    anual = df.groupby("ano").agg(
        precip_total=("precip", "sum"),
        dias_chuva=("precip", lambda s: (s >= 0.1).sum()),
        temp_media=("temp", "mean"),
        n_obs=("precip", "count"),
    )
    anual.to_csv(f"{OUT}/eda_anual.csv")
    fig, axes = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
    axes[0].plot(anual.index, anual.precip_total, lw=0.9, color="#1351b4")
    axes[0].set_ylabel("Precip. anual (mm)")
    axes[0].set_title("Serie centenaria ESALQ/USP (1917-2024)")
    axes[1].plot(anual.index, anual.dias_chuva, lw=0.9, color="#168821")
    axes[1].set_ylabel("Dias com chuva/ano")
    axes[2].plot(anual.index, anual.temp_media, lw=0.9, color="#c0392b")
    axes[2].set_ylabel("Temp. media anual (°C)")
    axes[2].set_xlabel("Ano")
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_eda_serie_anual.png", dpi=300)
    plt.close(fig)

    mensal = df.groupby("mes").agg(
        freq_chuva=("precip", lambda s: (s >= 0.1).mean()),
        precip_media=("precip", "mean"),
        temp_media=("temp", "mean"),
    )
    mensal.to_csv(f"{OUT}/eda_mensal.csv")
    fig, ax1 = plt.subplots(figsize=(8, 4.5))
    ax1.bar(mensal.index, mensal.freq_chuva * 100, color="#1351b4", alpha=0.75,
            label="Frequencia de dias com chuva (%)")
    ax1.set_xlabel("Mes")
    ax1.set_ylabel("Dias com chuva (%)")
    ax1.set_xticks(range(1, 13))
    ax2 = ax1.twinx()
    ax2.plot(mensal.index, mensal.temp_media, color="#c0392b", marker="o",
             label="Temp. media (°C)")
    ax2.set_ylabel("Temp. media (°C)")
    ax1.set_title("Climatologia mensal (1917-2024)")
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_eda_climatologia_mensal.png", dpi=300)
    plt.close(fig)

    chuva = df.loc[df.precip >= 0.1, "precip"]
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.2))
    axes[0].hist(chuva, bins=60, color="#1351b4")
    axes[0].set_xlabel("Precipitacao em dias chuvosos (mm)")
    axes[0].set_ylabel("Frequencia")
    axes[0].set_title("Distribuicao (dias >= 0,1 mm)")
    dados_box = [df.loc[(df.mes == m) & (df.precip >= 0.1), "precip"].dropna()
                 for m in range(1, 13)]
    axes[1].boxplot(dados_box, showfliers=False)
    axes[1].set_xlabel("Mes")
    axes[1].set_ylabel("Precip. em dias chuvosos (mm)")
    axes[1].set_title("Boxplot mensal (sem outliers)")
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_eda_distribuicao_boxplot.png", dpi=300)
    plt.close(fig)
    return anual, mensal


def acf_pacf(df):
    serie = df.precip.dropna()
    ocorr = (serie >= 0.1).astype(float)
    lags = 30
    tab = pd.DataFrame({
        "lag": range(lags + 1),
        "acf_precip": acf(serie, nlags=lags, fft=True),
        "pacf_precip": pacf(serie, nlags=lags, method="ywadjusted"),
        "acf_ocorrencia": acf(ocorr, nlags=lags, fft=True),
        "pacf_ocorrencia": pacf(ocorr, nlags=lags, method="ywadjusted"),
    })
    tab.to_csv(f"{OUT}/acf_pacf.csv", index=False)
    fig, axes = plt.subplots(2, 2, figsize=(9, 6), sharex=True)
    for ax, col, titulo in [
        (axes[0, 0], "acf_precip", "ACF - precipitacao diaria"),
        (axes[0, 1], "pacf_precip", "PACF - precipitacao diaria"),
        (axes[1, 0], "acf_ocorrencia", "ACF - ocorrencia de chuva"),
        (axes[1, 1], "pacf_ocorrencia", "PACF - ocorrencia de chuva"),
    ]:
        ax.bar(tab.lag, tab[col], color="#1351b4")
        lim = 1.96 / np.sqrt(len(serie))
        ax.axhline(lim, color="r", ls="--", lw=0.8)
        ax.axhline(-lim, color="r", ls="--", lw=0.8)
        ax.set_title(titulo)
        ax.set_xlabel("Lag (dias)")
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_acf_pacf.png", dpi=300)
    plt.close(fig)
    return tab


def sensibilidade_hiper(Xsub, ysub, Xval, yval):
    linhas = []
    configs_rf = (
        [("n_estimators", v, dict(n_estimators=v, max_depth=12)) for v in (100, 300, 600)]
        + [("max_depth", v, dict(n_estimators=300, max_depth=v)) for v in (8, 12, 20)]
        + [("min_samples_leaf", v, dict(n_estimators=300, max_depth=12, min_samples_leaf=v))
           for v in (1, 5, 20)]
    )
    for hiper, valor, kw in configs_rf:
        m = RandomForestClassifier(random_state=RNG, n_jobs=-1, **kw).fit(Xsub, ysub)
        p = m.predict_proba(Xval)[:, 1]
        linhas.append({"modelo": "Random Forest", "hiperparametro": hiper,
                       "valor": str(valor), **{k: metricas(yval, p)[k]
                                                for k in ("roc_auc", "pr_auc", "f1", "brier")}})
    configs_hgb = (
        [("max_iter", v, dict(max_iter=v, max_depth=8, learning_rate=0.05))
         for v in (100, 300, 600)]
        + [("learning_rate", v, dict(max_iter=300, max_depth=8, learning_rate=v))
           for v in (0.03, 0.05, 0.10)]
        + [("max_depth", v, dict(max_iter=300, max_depth=v, learning_rate=0.05))
           for v in (3, 5, 8)]
    )
    for hiper, valor, kw in configs_hgb:
        m = HistGradientBoostingClassifier(random_state=RNG, **kw).fit(Xsub, ysub)
        p = m.predict_proba(Xval)[:, 1]
        linhas.append({"modelo": "HistGradientBoosting", "hiperparametro": hiper,
                       "valor": str(valor), **{k: metricas(yval, p)[k]
                                                for k in ("roc_auc", "pr_auc", "f1", "brier")}})
    tab = pd.DataFrame(linhas)
    tab.to_csv(f"{OUT}/sensibilidade_hiperparametros.csv", index=False)
    return tab


def main():
    df, info = carregar()
    d, completo = preparar(df)
    info["linhas_modelo_completas"] = int(len(completo))
    info["excluidas_ausencia"] = int(len(d) - len(completo))
    print(json.dumps(info, indent=2, ensure_ascii=False))

    anual, mensal = figuras_eda(df, completo)
    print("\nClimatologia mensal:\n", mensal.round(3).to_string())
    tab_acf = acf_pacf(df)
    print("\nACF/PACF (lags 1-10):\n", tab_acf.head(11).round(3).to_string(index=False))

    masc_sub = completo.ano <= 2014
    masc_val = completo.ano.between(2015, 2019)
    masc_tr = completo.ano <= 2019
    masc_te = completo.ano >= 2020
    for nome, m in [("sub-treino", masc_sub), ("validacao", masc_val),
                    ("treino", masc_tr), ("teste", masc_te)]:
        sub = completo[m]
        print(f"{nome}: {len(sub)} dias, chuva t+1 = {sub.chuva_t1.mean():.2%}")
    X = completo[FEATURES]
    y = completo.chuva_t1

    # --- Validacao: limiar otimo por modelo probabilistico ---
    modelos_val = ajustar_modelos(X[masc_sub], y[masc_sub], X[masc_val])
    base_val = baselines_probabilisticos(completo, masc_sub, masc_val)
    limiares = {}
    for nome, (p, _, _) in modelos_val.items():
        if nome in ("Majoritario", "Persistencia"):
            continue
        limiares[nome] = melhor_limiar(y[masc_val], p)
    for nome, p in base_val.items():
        limiares[nome] = melhor_limiar(y[masc_val], p)
    print("\nLimiares otimos (F1) na validacao 2015-2019:")
    for k, (t, f1) in limiares.items():
        print(f"  {k}: limiar={t:.2f}  F1_val={f1:.4f}")

    # --- Teste: treino completo 1917-2019 ---
    modelos_te = ajustar_modelos(X[masc_tr], y[masc_tr], X[masc_te])
    base_te = baselines_probabilisticos(completo, masc_tr, masc_te)
    probs_te = {k: v[0] for k, v in modelos_te.items()}
    probs_te.update(base_te)
    yte = y[masc_te].values

    linhas = []
    for nome, p in probs_te.items():
        m50 = metricas(yte, p, 0.50)
        linha = {"modelo": nome, **{k: m50[k] for k in
                                    ("roc_auc", "pr_auc", "brier", "acuracia",
                                     "sensibilidade", "precisao", "f1")},
                 "tempo_treino_s": modelos_te.get(nome, (None, None, 0.0))[2]}
        if nome in limiares:
            t = limiares[nome][0]
            mc = metricas(yte, p, t)
            linha.update({"limiar_calibrado": t, "acuracia_cal": mc["acuracia"],
                          "sensibilidade_cal": mc["sensibilidade"],
                          "precisao_cal": mc["precisao"], "f1_cal": mc["f1"],
                          "tp_cal": mc["tp"], "fp_cal": mc["fp"],
                          "fn_cal": mc["fn"], "tn_cal": mc["tn"]})
        linhas.append(linha)
    tab = pd.DataFrame(linhas).sort_values("roc_auc", ascending=False)
    tab.to_csv(f"{OUT}/resultados_teste.csv", index=False)
    print("\nResultados no teste 2020-2024:\n", tab.round(4).to_string(index=False))

    boot = bootstrap_auc(yte, {k: probs_te[k] for k in
                               ("Persistencia", "Markov (persist. probabilistica)",
                                "Random Forest", "HistGradientBoosting")})
    print("\nBootstrap ROC-AUC:", json.dumps(boot, indent=2))

    # --- Curva de confiabilidade (calibracao) ---
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.plot([0, 1], [0, 1], "k--", label="Calibracao perfeita")
    for nome in ("Random Forest", "HistGradientBoosting", "Regressao Logistica"):
        p = probs_te[nome]
        bins = np.quantile(p, np.linspace(0, 1, 11))
        bins[0], bins[-1] = 0, 1
        idx = np.digitize(p, bins[1:-1])
        xs = [p[idx == i].mean() for i in range(10) if (idx == i).any()]
        ys = [yte[idx == i].mean() for i in range(10) if (idx == i).any()]
        ax.plot(xs, ys, marker="o", label=nome)
    ax.set_xlabel("Probabilidade prevista de chuva em t+1")
    ax.set_ylabel("Frequencia observada")
    ax.set_title("Curva de confiabilidade - teste 2020-2024")
    ax.legend()
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_calibracao.png", dpi=300)
    plt.close(fig)

    # --- Sensibilidade a hiperparametros (validacao) ---
    tab_hiper = sensibilidade_hiper(X[masc_sub], y[masc_sub], X[masc_val], y[masc_val])
    print("\nSensibilidade hiperparametros (validacao):\n",
          tab_hiper.round(4).to_string(index=False))

    # --- Modelos por estacao ---
    linhas_est = []
    teste = completo[masc_te].copy()
    for estacao in ("chuvosa", "seca"):
        m_tr = masc_tr & (completo.estacao == estacao)
        m_te = masc_te & (completo.estacao == estacao)
        for nome_modelo, fabrica in [
            ("Random Forest", lambda: RandomForestClassifier(
                n_estimators=300, max_depth=12, random_state=RNG, n_jobs=-1)),
            ("HistGradientBoosting", lambda: HistGradientBoostingClassifier(
                max_iter=300, max_depth=8, learning_rate=0.05, random_state=RNG)),
        ]:
            m_esp = fabrica().fit(X[m_tr], y[m_tr])
            p_esp = m_esp.predict_proba(X[m_te])[:, 1]
            p_glob = probs_te[nome_modelo][(completo.estacao[masc_te] == estacao).values]
            for escopo, p in [("global", p_glob), ("especializado", p_esp)]:
                mm = metricas(y[m_te].values, p, 0.50)
                linhas_est.append({"estacao": estacao, "modelo": nome_modelo,
                                   "escopo": escopo, "n_teste": int(m_te.sum()),
                                   "taxa_chuva": float(y[m_te].mean()),
                                   **{k: mm[k] for k in ("roc_auc", "pr_auc", "f1",
                                                         "sensibilidade", "precisao")}})
    tab_est = pd.DataFrame(linhas_est)
    tab_est.to_csv(f"{OUT}/modelos_por_estacao.csv", index=False)
    print("\nModelos por estacao:\n", tab_est.round(4).to_string(index=False))

    # --- Erros por mes e veranico (modelo escolhido: melhor AUC entre IA) ---
    ia = [n for n in ("Random Forest", "HistGradientBoosting")]
    escolhido = max(ia, key=lambda n: roc_auc_score(yte, probs_te[n]))
    lim = limiares[escolhido][0]
    teste["prob"] = probs_te[escolhido]
    teste["pred"] = (teste.prob >= lim).astype(int)
    teste["erro"] = np.select(
        [(teste.pred == 1) & (teste.chuva_t1 == 0),
         (teste.pred == 0) & (teste.chuva_t1 == 1),
         (teste.pred == 1) & (teste.chuva_t1 == 1)],
        ["FP_suspensao_indevida", "FN_irrigou_e_choveu", "TP_suspensao_correta"],
        default="TN")
    por_mes = teste.groupby("mes").agg(
        n=("chuva_t1", "size"), taxa_chuva=("chuva_t1", "mean"),
        fp=("erro", lambda s: (s == "FP_suspensao_indevida").sum()),
        fn=("erro", lambda s: (s == "FN_irrigou_e_choveu").sum()),
        tp=("erro", lambda s: (s == "TP_suspensao_correta").sum()),
    )
    por_mes["taxa_fp_sobre_secos"] = por_mes.fp / (por_mes.n * (1 - por_mes.taxa_chuva))
    por_mes["taxa_fn_sobre_chuvosos"] = por_mes.fn / (por_mes.n * por_mes.taxa_chuva)
    por_mes.to_csv(f"{OUT}/erros_por_mes.csv")
    print(f"\nErros por mes ({escolhido}, limiar {lim:.2f}):\n",
          por_mes.round(3).to_string())

    teste["faixa_veranico"] = pd.cut(
        teste.veranico, [-1, 0, 2, 5, 10, 999],
        labels=["choveu em t", "1-2 dias", "3-5 dias", "6-10 dias", ">10 dias"])
    por_ver = teste.groupby("faixa_veranico", observed=True).agg(
        n=("chuva_t1", "size"), taxa_chuva=("chuva_t1", "mean"),
        prob_media=("prob", "mean"),
        fp=("erro", lambda s: (s == "FP_suspensao_indevida").sum()),
        fn=("erro", lambda s: (s == "FN_irrigou_e_choveu").sum()),
    )
    por_ver.to_csv(f"{OUT}/erros_por_veranico.csv")
    print("\nErros por veranico antecedente:\n", por_ver.round(3).to_string())

    # Decisao operacional por 100 dias, no limiar calibrado
    mc = metricas(yte, probs_te[escolhido], lim)
    decisao = {
        "modelo": escolhido, "limiar": lim,
        "por_100_dias": {k: round(100 * mc[k] / len(yte), 1)
                         for k in ("tp", "fp", "fn", "tn")},
        "suspensoes_por_100_dias": round(100 * (mc["tp"] + mc["fp"]) / len(yte), 1),
        "precisao_suspensao": mc["precisao"],
    }
    print("\nDecisao operacional:", json.dumps(decisao, indent=2))

    # --- Importancia por permutacao RF e HGB ---
    for nome in ia:
        modelo = modelos_te[nome][1]
        perm = permutation_importance(
            modelo, X[masc_te], y[masc_te], scoring="roc_auc",
            n_repeats=20, random_state=RNG, n_jobs=-1)
        imp = pd.DataFrame({"variavel": FEATURES,
                            "queda_auc_media": perm.importances_mean,
                            "queda_auc_dp": perm.importances_std}
                           ).sort_values("queda_auc_media", ascending=False)
        imp.to_csv(f"{OUT}/importancia_{nome.replace(' ', '_')}.csv", index=False)
        print(f"\nImportancia por permutacao - {nome}:\n", imp.round(4).to_string(index=False))

    resumo = {"info_dados": info, "limiares_validacao": limiares,
              "bootstrap_auc": boot, "decisao_operacional": decisao}
    with open(f"{OUT}/resumo.json", "w", encoding="utf-8") as f:
        json.dump(resumo, f, indent=2, ensure_ascii=False, default=float)
    print("\nConcluido. Saidas em", OUT)


if __name__ == "__main__":
    main()
