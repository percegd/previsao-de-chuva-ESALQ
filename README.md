# Previsão de Chuva para o Dia Seguinte com um Século de Dados: Aprendizado de Máquina e Suspensão Preventiva da Irrigação

Trabalho final da disciplina **LEB5052 – Inteligência Artificial em Biossistemas: Princípios e Aplicações**
Departamento de Engenharia de Biossistemas, Escola Superior de Agricultura "Luiz de Queiroz" (ESALQ/USP) – Piracicaba, SP

**Autores:** Arthur Cruvinel Marques; Renato Augusto Pamplona Pereira; Roberto Fray da Silva

> **Versão atual: V2** (branch `revisao-v2`). A V2 atende à revisão do docente: revisão de literatura, método separado de resultados, baselines clássicos probabilísticos (climatologia mensal e cadeia de Markov mensal), calibração das probabilidades, sensibilidade a hiperparâmetros, modelos por estação e sensibilidade do alvo (≥1, ≥5 e ≥10 mm). Os arquivos da V1 (`Artigo_Final_*`, `trabalho_final_leb5052.py`, notebook do Colab e `figures_final/`) foram mantidos apenas como histórico e **não** correspondem aos números do artigo V2.

---

## Sobre o projeto (V2)

Modelagem preditiva supervisionada (classificação binária) para prever a ocorrência de chuva no dia seguinte (`≥ 0,1 mm` em t+1) a partir da série histórica diária de precipitação e temperatura do Posto Meteorológico do Departamento de Engenharia de Biossistemas da ESALQ/USP (01/01/1917 a 30/04/2024; calendário de 365 dias/ano, sem 29/02; grade completa ano × dia do ano com 39.175 registros).

Decisões centrais da V2:

- **Sem imputação.** Faltam 352 observações de precipitação e 750 de temperatura, concentradas em blocos longos no início dos anos 1970 (até 184 e 462 dias consecutivos). Linhas cuja janela de variáveis ou cujo alvo contém ausência são excluídas (868 linhas; restam 38.307 dias completos). A V1 preenchia essas lacunas por *forward-fill*, inclusive no alvo, o que inflava artificialmente a persistência.
- **Partição estritamente cronológica:** sub-treino 1917–2014, validação 2015–2019 (escolha do limiar de decisão e exame de hiperparâmetros) e teste independente 2020–2024, com retreino até 2019 para o teste.
- **Sete modelos comparados:** majoritário, climatologia mensal, persistência determinística, cadeia de Markov mensal de primeira ordem, regressão logística, Random Forest e HistGradientBoosting. O limiar de decisão de cada modelo probabilístico é escolhido na validação pela mesma regra (argmax do F1).
- **Resultado principal (teste 2020–2024):** Random Forest e HistGradientBoosting empatam em ROC-AUC (0,781; diferença pareada com IC95 de −0,004 a +0,005), cerca de 0,01 acima da cadeia de Markov (0,771) e acima da climatologia (0,718) e da persistência (0,689). Com limiar 0,26, o Random Forest detecta 82,7% dos dias chuvosos, com precisão de 47,7% e F1 de 0,605 — 53 suspensões de irrigação a cada 100 dias, 28 delas indevidas. O artigo apresenta cenários de limiar por custo–perda em vez de um limiar único "ótimo".

O checklist que liga cada anotação da revisão à ação correspondente na V2 está em `REVISAO_V2.md`.

---

## Estrutura dos arquivos

```
├── Artigo_V2_LEB5052_ESALQ.docx/.pdf     # Artigo V2 (18 páginas) — gerado por artigo_v2/gerar_artigo_v2.py;
│                                         # binários não versionados nesta branch
├── REVISAO_V2.md                         # Checklist da revisão: anotação → ação na V2
├── analise_v2.py                         # Análise V2 completa (sem imputação, baselines, calibração)
├── analise_alvos.py                      # Sensibilidade do alvo (≥1, ≥5 e ≥10 mm)
├── figuras_v2.py                         # Figuras do artigo V2
├── artigo_v2/                            # Geração do artigo V2 (texto e montagem do .docx)
├── resultados_v2/                        # Tabelas e resumos (CSV/JSON) da análise V2; figuras PNG geradas
│                                         # por figuras_v2.py, não versionadas nesta branch
├── requirements-v2.txt                   # Versões fixadas das bibliotecas (reprodutibilidade)
├── Dados_chuva_esalq.csv                 # Base climatológica diária original (1917–2024)
│
│   # Histórico da V1 — não corresponde aos números da V2:
├── Artigo_Final_LEB5052_ESALQ.docx/.pdf  # Artigo V1
├── Apresentacao_Final_LEB5052_ESALQ.pdf  # Apresentação da V1
├── trabalho_final_leb5052.py             # Script da V1 (com forward-fill)
├── Trabalho_Final_LEB5052_Colab.ipynb    # Notebook da V1
└── figures_final/                        # Figuras da V1
```

---

## Como reproduzir a V2

Instale as versões fixadas e execute a análise:

```bash
pip install -r requirements-v2.txt
python analise_v2.py
python analise_alvos.py
python figuras_v2.py
```

As tabelas e figuras são gravadas em `resultados_v2/`. Os números do artigo V2 foram gerados com essas versões; com versões diferentes do scikit-learn, os resultados podem variar na terceira casa decimal.

---

## Variáveis

Doze variáveis preditoras observadas até o dia t (chuva e temperatura em t, defasagens de chuva em t−1, t−2, t−3 e t−7, defasagens de temperatura em t−1 e t−2, chuva acumulada em 7 dias, temperatura média de 3 dias, dia do ano e mês real derivado do calendário de 365 dias) e o alvo binário: chuva em t+1 ≥ 0,1 mm. A Tabela 1 do artigo traz a descrição e a justificativa de cada variável.
