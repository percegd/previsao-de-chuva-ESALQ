# -*- coding: utf-8 -*-
"""
Sensibilidade do alvo: chuva em t+1 >= 0,1 / 1 / 5 / 10 mm.
Responde a critica de que 0,1 mm e ocorrencia meteorologica, nao chuva
agronomicamente util para suspender irrigacao. Mesma particao temporal e
mesmas variaveis da analise_v2; limiar escolhido na validacao (argmax F1).
"""
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier

from analise_v2 import FEATURES, OUT, RNG, carregar, melhor_limiar, metricas, preparar


def main():
    df, _ = carregar()
    _, completo = preparar(df)
    X = completo[FEATURES]
    masc_sub = completo.ano <= 2014
    masc_val = completo.ano.between(2015, 2019)
    masc_tr = completo.ano <= 2019
    masc_te = completo.ano >= 2020

    linhas = []
    for limiar_mm in (0.1, 1.0, 5.0, 10.0):
        y = (completo.alvo_precip >= limiar_mm).astype(int)
        for nome, fabrica in [
            ("Random Forest", lambda: RandomForestClassifier(
                n_estimators=300, max_depth=12, random_state=RNG, n_jobs=-1)),
            ("HistGradientBoosting", lambda: HistGradientBoostingClassifier(
                max_iter=300, max_depth=8, learning_rate=0.05, random_state=RNG)),
            ("Persistencia", None),
        ]:
            if fabrica is None:
                p_val = (completo.precip_t[masc_val] >= limiar_mm).astype(float).values
                p_te = (completo.precip_t[masc_te] >= limiar_mm).astype(float).values
                lim = None
            else:
                m_val = fabrica().fit(X[masc_sub], y[masc_sub])
                lim, _ = melhor_limiar(y[masc_val], m_val.predict_proba(X[masc_val])[:, 1])
                m = fabrica().fit(X[masc_tr], y[masc_tr])
                p_te = m.predict_proba(X[masc_te])[:, 1]
            m50 = metricas(y[masc_te].values, p_te, 0.50)
            linha = {
                "alvo_mm": limiar_mm, "modelo": nome,
                "prevalencia_teste": float(y[masc_te].mean()),
                **{k: m50[k] for k in ("roc_auc", "pr_auc", "brier", "acuracia",
                                       "sensibilidade", "precisao", "f1")},
            }
            if lim is not None:
                mc = metricas(y[masc_te].values, p_te, lim)
                linha.update({"limiar_calibrado": lim, "f1_cal": mc["f1"],
                              "sensibilidade_cal": mc["sensibilidade"],
                              "precisao_cal": mc["precisao"]})
            linhas.append(linha)
            print(linha)
    tab = pd.DataFrame(linhas)
    tab.to_csv(f"{OUT}/sensibilidade_alvo.csv", index=False)
    print("\n", tab.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
