# -*- coding: utf-8 -*-
"""Figuras e numeros complementares da V2 (ROC, importancia RF, cenarios de
limiar custo-perda, tendencias anuais, matrizes de confusao)."""
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import confusion_matrix, roc_auc_score, roc_curve

from analise_v2 import (
    FEATURES, OUT, RNG, baselines_probabilisticos, carregar, metricas, preparar,
)

NOMES = {
    "precip_t": "Chuva no dia t (mm)",
    "temp_t": "Temperatura media em t (°C)",
    "mes": "Mes do ano",
    "dia_do_ano": "Dia do ano",
    "precip_lag1": "Chuva em t-1 (mm)",
    "precip_lag2": "Chuva em t-2 (mm)",
    "precip_lag3": "Chuva em t-3 (mm)",
    "precip_lag7": "Chuva em t-7 (mm)",
    "temp_lag1": "Temperatura em t-1 (°C)",
    "temp_lag2": "Temperatura em t-2 (°C)",
    "precip_acum7": "Chuva acumulada 7 dias (mm)",
    "temp_media3": "Temperatura media 3 dias (°C)",
}


def main():
    df, _ = carregar()
    _, completo = preparar(df)
    X, y = completo[FEATURES], completo.chuva_t1
    masc_tr, masc_te = completo.ano <= 2019, completo.ano >= 2020
    masc_sub, masc_val = completo.ano <= 2014, completo.ano.between(2015, 2019)

    rf = RandomForestClassifier(
        n_estimators=300, max_depth=12, random_state=RNG, n_jobs=-1).fit(X[masc_tr], y[masc_tr])
    hgb = HistGradientBoostingClassifier(
        max_iter=300, max_depth=8, learning_rate=0.05, random_state=RNG).fit(X[masc_tr], y[masc_tr])
    base = baselines_probabilisticos(completo, masc_tr, masc_te)
    probs = {
        "Random Forest": rf.predict_proba(X[masc_te])[:, 1],
        "HistGradientBoosting": hgb.predict_proba(X[masc_te])[:, 1],
        "Markov mensal": base["Markov (persist. probabilistica)"],
        "Climatologia mensal": base["Climatologia mensal"],
    }
    yte = y[masc_te].values

    # ROC
    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    for nome, p in probs.items():
        fpr, tpr, _ = roc_curve(yte, p)
        ax.plot(fpr, tpr, lw=1.8,
                label=f"{nome} (AUC = {roc_auc_score(yte, p):.3f})".replace(".", ","))
    pred_pers = (X[masc_te].precip_t >= 0.1).astype(int).values
    tn, fp, fn, tp = confusion_matrix(yte, pred_pers).ravel()
    ax.scatter([fp / (fp + tn)], [tp / (tp + fn)], color="#8e44ad", s=60, zorder=5,
               label="Persistencia (ponto operacional)")
    ax.plot([0, 1], [0, 1], "k--", lw=1, label="Acaso (AUC = 0,500)")
    ax.set_xlabel("Taxa de falsos positivos")
    ax.set_ylabel("Taxa de verdadeiros positivos")
    ax.set_title("Curvas ROC - teste independente (2020-2024)")
    ax.legend(loc="lower right", fontsize=9)
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_roc_v2.png", dpi=300)
    plt.close(fig)

    # Matrizes de confusao no limiar calibrado (0,26)
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8))
    for ax, nome in zip(axes, ["Random Forest", "HistGradientBoosting", "Markov mensal"]):
        cm = confusion_matrix(yte, (probs[nome] >= 0.26).astype(int))
        ax.imshow(cm, cmap="Blues")
        for i in range(2):
            for j in range(2):
                ax.text(j, i, str(cm[i, j]), ha="center", va="center",
                        color="white" if cm[i, j] > cm.max() / 2 else "black", fontsize=13)
        ax.set_xticks([0, 1], ["Seco", "Chuva"])
        ax.set_yticks([0, 1], ["Seco", "Chuva"])
        ax.set_xlabel("Previsto para t+1")
        ax.set_title(nome)
    axes[0].set_ylabel("Observado em t+1")
    fig.suptitle("Matrizes de confusao - limiar 0,26 (teste 2020-2024)")
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_matrizes_v2.png", dpi=300)
    plt.close(fig)

    # Importancia RF com nomes da literatura
    perm = permutation_importance(
        rf, X[masc_te], y[masc_te], scoring="roc_auc",
        n_repeats=20, random_state=RNG, n_jobs=-1)
    ordem = np.argsort(perm.importances_mean)
    fig, ax = plt.subplots(figsize=(8.6, 5.2))
    ax.barh([NOMES[FEATURES[i]] for i in ordem], perm.importances_mean[ordem],
            xerr=perm.importances_std[ordem], color="#1351b4", alpha=0.85)
    ax.set_xlabel("Queda media na ROC-AUC ao permutar a variavel")
    ax.set_title("Importancia por permutacao - Random Forest (teste 2020-2024)")
    ax.axvline(0, color="#7f8c8d", lw=0.8)
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_importancia_rf_v2.png", dpi=300)
    plt.close(fig)

    # Cenarios de limiar (custo-perda) para o RF no teste
    linhas = []
    for lim in (0.20, 0.26, 0.35, 0.50):
        m = metricas(yte, probs["Random Forest"], lim)
        linhas.append({
            "limiar": lim, "sensibilidade": m["sensibilidade"],
            "precisao": m["precisao"], "f1": m["f1"], "acuracia": m["acuracia"],
            "suspensoes_100d": 100 * (m["tp"] + m["fp"]) / len(yte),
            "suspensoes_corretas_100d": 100 * m["tp"] / len(yte),
            "suspensoes_indevidas_100d": 100 * m["fp"] / len(yte),
            "chuvas_perdidas_100d": 100 * m["fn"] / len(yte),
        })
    cenarios = pd.DataFrame(linhas)
    cenarios.to_csv(f"{OUT}/cenarios_limiar_rf.csv", index=False)
    print(cenarios.round(4).to_string(index=False))

    # Brier skill score vs climatologia
    from sklearn.metrics import brier_score_loss
    b_clim = brier_score_loss(yte, probs["Climatologia mensal"])
    bss = {k: 1 - brier_score_loss(yte, p) / b_clim for k, p in probs.items()}
    print("Brier skill vs climatologia:", json.dumps(bss, indent=2))

    # Tendencias anuais (anos completos 1917-2023)
    anual = df[df.ano <= 2023].groupby("ano").agg(
        precip_total=("precip", "sum"),
        dias_chuva=("precip", lambda s: (s >= 0.1).sum()),
        temp_media=("temp", "mean"),
        n_precip=("precip", "count"),
    )
    tendencias = {}
    for col in ("precip_total", "dias_chuva", "temp_media"):
        sub = anual[anual.n_precip >= 360] if col != "temp_media" else anual.dropna()
        r = stats.linregress(sub.index, sub[col])
        tendencias[col] = {
            "inclinacao_por_decada": float(r.slope * 10),
            "p_valor": float(r.pvalue), "r": float(r.rvalue),
            "anos_usados": int(len(sub)),
            "media": float(sub[col].mean()), "dp": float(sub[col].std()),
        }
    print("Tendencias:", json.dumps(tendencias, indent=2))
    with open(f"{OUT}/complementos.json", "w", encoding="utf-8") as f:
        json.dump({"brier_skill_vs_climatologia": bss, "tendencias_anuais": tendencias},
                  f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
