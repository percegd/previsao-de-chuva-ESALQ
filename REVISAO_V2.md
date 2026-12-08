# Revisão V2 — checklist a partir do e-mail e do PDF anotado do Prof. Fray (07/12/2026)

Prazo V2 no e-Disciplinas: **18/12/2026, 23h**. Branch: `revisao-v2`.

## Problemas encontrados no código/dados além das anotações

1. **Forward-fill sobre lacunas longas** — precipitação ausente em blocos de até
   184 dias (1971) e 149 dias (1972); temperatura até 462 dias. A V1 preenchia
   tudo com o último valor e construía o alvo sobre valor imputado, inflando a
   persistência. V2: exclusão de linhas sem observação na janela/alvo
   (validação e teste não têm ausências; só o treino é afetado).
2. **Calendário de 365 dias** — todo ano tem 365 registros (29/02 ausente) e
   1972 não tem o dia 32, fazendo os lags saltarem um dia. V2: grade completa
   ano × dia-do-ano, ausência declarada.
3. **Mês aproximado** — V1: `mes = (dia-1)//30 + 1`. V2: mês real do dia do ano.
4. **Limiar 0,35 injustificado** — na validação da V1 o F1 era maior em 0,30
   (0,6282) do que em 0,35 (0,6210). V2: limiar = argmax F1 na validação,
   igual para todos os modelos probabilísticos.
5. **Título promete probabilidade, mas calibração nunca foi avaliada.**
   V2: Brier score + curva de confiabilidade.
6. **Alvo ≥ 0,1 mm é ocorrência meteorológica, não chuva útil para irrigação.**
   V2: sensibilidade de alvo (≥1, ≥5, ≥10 mm) como resultado, e definição
   operacional honesta de "suspensão preventiva" (adiamento de 1 dia,
   custo–perda de Murphy, 1977).
7. **Números do artigo não reproduzem exatamente** com scikit-learn atual
   (RF AUC 0,7802 vs. 0,7782 no artigo). V2: fixar versões em requirements.

## Anotações do Fray → ação

| Pedido | Ação na V2 | Status |
|---|---|---|
| Revisão de literatura (problema, alternativas, estado da arte) | Nova seção; 24 referências verificadas em `../revisao-literatura.md` | Pesquisa pronta; redação pendente |
| Justificar problema (extremos, eficiência de irrigação) | Lesk 2016, Ray 2015, Carvalho 2020, Geirinhas 2021, FAO-56, Cai 2011 | Idem |
| Alternativas: redes neurais, modelos climatológicos/NWP | Esteves 2019, LSTM na revisão; baselines climatologia mensal + Markov no código | Código feito |
| Pergunta de pesquisa; definir suspensão preventiva | Definição operacional custo–perda | Redação pendente |
| Separar método de resultados; seções = Figura 1 | Reestruturar docx | Pendente |
| Variáveis com nomes da literatura, notação t/t+1 | Renomear no texto e nas figuras | Código renomeado; texto pendente |
| Título mais curto | Proposta na redação | Pendente |
| Hiperparâmetros: 3 valores × 3 hiperparâmetros | `analise_v2.py`, avaliado na validação | Feito |
| Modelo estação chuvosa vs. seca | Global vs. especializado por estação | Feito |
| ACF/PACF, série temporal, distribuição, boxplot | Figuras EDA em `resultados_v2/` | Feito |
| Erros por fase do ciclo / impacto na decisão | Erros por mês e por veranico; decisão por 100 dias | Feito |
| Revisar escolha HGB vs. RF/persistência (Tabela 2) | Comparação justa com baselines probabilísticos, IC bootstrap, calibração | Feito |
| Discutir resultados vs. literatura | Ejike et al. 2025 como benchmark comparável (AUC 0,686–0,852) | Pesquisa pronta |
| Conclusões: 3 parágrafos curtos, responder à pergunta | Reescrever | Pendente |
| Referências formatadas e mais numerosas | ABNT a partir do relatório de literatura | Pendente |

## Ordem de trabalho até 18/12

1. Rodar `analise_v2.py` e `analise_alvos.py`; congelar números da V2.
2. Reescrever o artigo (docx) com nova estrutura e literatura.
3. Regenerar figuras/tabelas com os números novos; conferir um a um contra o texto.
4. Revisão final de ABNT, resumo/abstract com números novos.
