# -*- coding: utf-8 -*-
"""Texto integral do artigo V2. Estrutura: lista de blocos
(tipo, conteudo). Tipos: titulo, autores, afiliacao, secao, subsecao,
paragrafo, resumo_titulo, resumo, palavras, legenda_tabela, tabela,
legenda_figura, figura, fonte, referencia."""

TITULO = ("PREVISÃO DE CHUVA PARA O DIA SEGUINTE COM UM SÉCULO DE DADOS: "
          "APRENDIZADO DE MÁQUINA E SUSPENSÃO PREVENTIVA DA IRRIGAÇÃO")

RESUMO = (
    "Prever se vai chover no dia seguinte ajuda a decidir se uma irrigação programada "
    "pode ser adiada, economizando água e energia sem expor a cultura a déficit hídrico "
    "desnecessário. Este trabalho avalia modelos de aprendizado de máquina supervisionado "
    "para prever a ocorrência de chuva no dia seguinte (t+1) a partir da série diária de "
    "precipitação e temperatura do Posto Meteorológico da ESALQ/USP, em Piracicaba-SP, "
    "entre 1917 e 2024. Foram usadas 12 variáveis observadas até o dia t, divisão "
    "estritamente cronológica (sub-treino 1917–2014, validação 2015–2019 para escolha do "
    "limiar de decisão e teste independente 2020–2024) e exclusão das linhas com ausência "
    "de observação, sem imputação. Compararam-se climatologia mensal, persistência, cadeia "
    "de Markov mensal, regressão logística, Random Forest e HistGradientBoosting. No teste, "
    "Random Forest e HistGradientBoosting empataram em ROC-AUC (0,781), apenas cerca de 0,01 "
    "acima da cadeia de Markov (0,771) e acima da climatologia (0,718) e da persistência "
    "determinística (0,689). Com limiar de 0,26, escolhido na validação, o Random Forest "
    "detectou 82,7% dos dias chuvosos, com precisão de 47,7% e F1 de 0,605. A discriminação "
    "se manteve (ROC-AUC entre 0,76 e 0,78) ao elevar o alvo para chuvas de pelo menos 5 mm "
    "e 10 mm, mais relevantes para a irrigação, embora com precisão menor. Conclui-se que, "
    "com dados de uma única estação, o aprendizado de máquina supera por pouco o melhor "
    "modelo clássico; seu valor está na probabilidade bem calibrada para a decisão de "
    "adiar a irrigação, e não em um salto de habilidade preditiva."
)

ABSTRACT = (
    "Predicting whether it will rain tomorrow helps decide whether a scheduled irrigation "
    "can be postponed, saving water and energy without exposing the crop to unnecessary "
    "water deficit. This study evaluates supervised machine learning models to predict "
    "rainfall occurrence on the following day (t+1) from the daily precipitation and "
    "temperature series of the ESALQ/USP Meteorological Station in Piracicaba, Brazil, "
    "from 1917 to 2024. Twelve predictors observed up to day t were used, with a strictly "
    "chronological split (sub-training 1917–2014, validation 2015–2019 for threshold "
    "selection, and an independent test set 2020–2024) and exclusion of rows with missing "
    "observations, without imputation. Monthly climatology, persistence, a monthly Markov "
    "chain, logistic regression, Random Forest, and HistGradientBoosting were compared. "
    "On the test set, Random Forest and HistGradientBoosting tied in ROC-AUC (0.781), only "
    "about 0.01 above the Markov chain (0.771) and above climatology (0.718) and "
    "deterministic persistence (0.689). With a 0.26 threshold chosen on validation, Random "
    "Forest detected 82.7% of rainy days, with 47.7% precision and an F1-score of 0.605. "
    "Discrimination held (ROC-AUC between 0.76 and 0.78) when the target was raised to "
    "rainfall of at least 5 mm and 10 mm, which is more relevant for irrigation, albeit "
    "with lower precision. With data from a single station, machine learning only slightly "
    "outperforms the best classical model; its value lies in a well-calibrated probability "
    "for the decision to postpone irrigation, rather than in a leap in predictive skill."
)

BLOCOS = [
    ("secao", "1 INTRODUÇÃO"),
    ("paragrafo",
     "Os sistemas agrícolas dependem diretamente do comportamento do tempo no curto prazo "
     "(WOLFERT et al., 2017; LIAKOS et al., 2018). Na rotina do campo, saber se vai chover "
     "no dia seguinte faz diferença em operações sensíveis ao clima, como irrigação, "
     "pulverização, adubação e colheita. Irrigar na véspera de uma chuva desperdiça água "
     "e energia, pode encharcar o solo e lixiviar nutrientes. Suspender a irrigação por "
     "um falso alarme de chuva, por outro lado, pode impor déficit hídrico à cultura. "
     "A decisão é, portanto, assimétrica: os dois erros têm custos diferentes, que variam "
     "com a cultura, o estádio fenológico e a reserva de água no solo."),
    ("paragrafo",
     "Na prática, essa decisão costuma se apoiar em médias históricas, no balanço hídrico "
     "ou na repetição do tempo do dia anterior, conhecida como persistência (WILKS, 2011). "
     "Esses métodos são referências úteis, mas têm dificuldade para acompanhar viradas "
     "rápidas de tempo e, na forma determinística, não oferecem uma probabilidade que "
     "permita ajustar o risco. Técnicas de aprendizado de máquina, subárea da inteligência "
     "artificial voltada a encontrar padrões em grandes bases de dados (JAMES et al., 2023), "
     "surgem como alternativa para estimar essa probabilidade a partir do histórico local "
     "(KAMILARIS; KARTAKOULLIS; PRENAFETA-BOLDÚ, 2017; LIAKOS et al., 2018)."),
    ("paragrafo",
     "Neste trabalho, suspensão preventiva da irrigação é a decisão de adiar por um dia "
     "uma irrigação programada quando a probabilidade prevista de chuva no dia seguinte "
     "supera um limiar de decisão. O limiar reflete o custo relativo de irrigar "
     "desnecessariamente frente ao custo de não irrigar e a chuva não ocorrer, no espírito "
     "do modelo custo–perda de Murphy (1977) e da decisão sensível a custos de Elkan "
     "(2001). A decisão é preventiva porque é tomada antes do evento, com base em "
     "probabilidade, e é um adiamento, não o cancelamento definitivo da lâmina, de modo "
     "que o risco agronômico de um falso alarme é limitado pelo balanço hídrico do solo "
     "(ALLEN et al., 1998; FERERES; SORIANO, 2007)."),
    ("paragrafo",
     "A pergunta de pesquisa é: com apenas precipitação e temperatura diárias de uma única "
     "estação, modelos de aprendizado de máquina preveem a ocorrência de chuva no dia "
     "seguinte melhor do que os modelos clássicos de climatologia, persistência e cadeia "
     "de Markov, a ponto de sustentar uma regra de suspensão preventiva da irrigação? "
     "Para respondê-la, este trabalho usa mais de um século de registros do Posto "
     "Meteorológico da ESALQ/USP, em Piracicaba-SP, com validação estritamente temporal, "
     "comparação com baselines clássicos probabilísticos, avaliação da calibração das "
     "probabilidades e análise do compromisso entre detectar chuvas e gerar falsos "
     "alarmes. A seção 2 revisa a literatura, a seção 3 descreve o método, a seção 4 "
     "apresenta e discute os resultados e a seção 5 conclui."),

    ("secao", "2 REVISÃO DE LITERATURA"),
    ("subsecao", "2.1 Extremos climáticos e a decisão diária de irrigar"),
    ("paragrafo",
     "A variabilidade climática explica cerca de um terço da variabilidade interanual da "
     "produtividade das principais culturas (RAY et al., 2015), e secas e calor extremo "
     "reduziram a produção nacional de cereais em 9 a 10% nos anos de desastre registrados "
     "entre 1964 e 2007 (LESK; ROWHANI; RAMANKUTTY, 2016). Índices combinados de onda de "
     "calor, seca e excesso hídrico explicam mais de 40% da variabilidade da produção "
     "global de trigo, com o excesso de água prejudicando tanto quanto a seca em vários "
     "países (ZAMPIERI et al., 2017) — os dois lados do erro de irrigação têm custo. No "
     "Brasil, extremos já produziram perdas agrícolas elevadas, inclusive no Sudeste "
     "(CARVALHO et al., 2020), região em que os episódios compostos de seca e onda de "
     "calor no verão aumentaram de forma significativa entre 1980 e 2018 (GEIRINHAS et al., "
     "2021). Decisões diárias de manejo sensíveis ao tempo, como irrigar ou adiar, têm, "
     "portanto, valor econômico mensurável."),
    ("subsecao", "2.2 Manejo de irrigação, chuva efetiva e suspensão preventiva"),
    ("paragrafo",
     "A lâmina de irrigação necessária depende da evapotranspiração da cultura, da depleção "
     "admissível da água no solo e da fração da chuva que é efetiva, isto é, que repõe o "
     "armazenamento da zona radicular (ALLEN et al., 1998). Aplicar abaixo da demanda "
     "plena pode ser estratégia racional: a irrigação deficitária, concentrada nos "
     "estádios menos sensíveis, eleva a produtividade da água sem perda proporcional de "
     "rendimento (FERERES; SORIANO, 2007), desde que os indicadores de desempenho sejam "
     "bem definidos (PEREIRA; CORDERY; IACOVIDES, 2012). Não existe, porém, um limiar "
     "universal de chuva, em milímetros, que justifique suspender a irrigação: ele depende "
     "da cultura, do estádio, da depleção atual e da chuva efetiva esperada. Chuva de "
     "0,1 mm, em particular, é ocorrência meteorológica, não chuva agronomicamente útil, "
     "pois tende a ser interceptada e evaporada antes de repor o solo. Por isso, além do "
     "alvo de ocorrência, este trabalho examina alvos de chuva de pelo menos 1, 5 e 10 mm."),
    ("subsecao", "2.3 Alternativas de previsão: climatologia, Markov, previsão numérica e inteligência artificial"),
    ("paragrafo",
     "Do lado estatístico clássico, climatologia, persistência e cadeias de Markov para "
     "dias secos e úmidos são as referências mínimas que qualquer modelo precisa superar. "
     "Stern e Coe (1984) modelaram a chuva diária em duas partes: a ocorrência como cadeia "
     "de Markov com probabilidades de transição dependentes da estação e a quantidade, em "
     "dias úmidos, por uma distribuição gama. Wilks (2011) estabelece que habilidade "
     "preditiva é desempenho relativo a uma referência, medida por escores como o de Brier. "
     "Do lado físico, a previsão numérica do tempo (NWP, na sigla em inglês) é o estado da "
     "arte operacional, com ganho histórico de cerca de um dia de antecedência útil por "
     "década (BAUER; THORPE; BRUNET, 2015). Redes neurais profundas podem complementar "
     "essa cadeia em tarefas específicas de usuário final, explorando padrões locais, mas "
     "não a substituem trivialmente (SCHULTZ et al., 2021). Um modelo local como o deste "
     "trabalho é, portanto, um complemento de baixo custo onde a previsão operacional não "
     "está incorporada à decisão, e não um substituto dela."),
    ("paragrafo",
     "Do lado do aprendizado de máquina, redes neurais já foram aplicadas à ocorrência de "
     "chuva no Brasil: Esteves, Rolim e Ferraudo (2019) usaram perceptrons multicamadas "
     "binários para chuva acumulada em 3 a 7 dias em dez regiões agrícolas, com acurácia "
     "média de 78% no verão e 56% no outono, evidenciando forte variação sazonal da "
     "previsibilidade. Arquiteturas profundas e recorrentes, como autoencoders com "
     "perceptron (HERNÁNDEZ et al., 2016) e redes LSTM (POORNIMA; PUSHPALATHA, 2019; "
     "BARRERA-ANIMAS et al., 2022), são o estado da arte para prever quantidade de chuva, "
     "mas seus erros (RMSE, MAE) não são comparáveis à discriminação de ocorrência. Em "
     "séries tabulares, métodos de árvores frequentemente rivalizam com redes recorrentes: "
     "da Silva et al. (2025), prevendo quantidade regional de chuva no Brasil com dados de "
     "reanálise, obtiveram erro absoluto médio menor com Random Forest do que com LSTM. O "
     "benchmark mais comparável a este trabalho é Ejike, Ndzi e Shakir (2025), que "
     "previram ocorrência de chuva no dia seguinte só com variáveis locais diárias: a "
     "ROC-AUC do Random Forest variou de 0,686 em sítio tropical a 0,688–0,852 em sítios "
     "temperados. É contra essa faixa que o resultado de Piracicaba deve ser lido."),
    ("subsecao", "2.4 Valor da previsão na decisão e lacuna deste trabalho"),
    ("paragrafo",
     "Incorporar previsão probabilística de chuva ao escalonamento da irrigação já "
     "demonstrou valor: Cai, Hejazi e Wang (2011) obtiveram ganho adicional de lucro de "
     "2,4 a 8,5% e economia de água de 11 a 27% frente ao cenário sem chuva prevista, com "
     "valor maior em anos normais e úmidos do que em anos secos. Regras simples com o "
     "total de chuva previsto em três dias economizaram de 0 a 100 mm de água sem perda "
     "significativa de produtividade em arroz irrigado (CAO et al., 2019). Murphy (1977) "
     "formaliza o critério: agir preventivamente compensa quando a probabilidade do evento "
     "supera a razão entre o custo da ação e a perda evitada. A lacuna que este trabalho "
     "ocupa é estimar essa probabilidade apenas com o histórico de uma estação local, em "
     "série secular, avaliá-la temporalmente contra os baselines clássicos e traduzi-la em "
     "regra de adiamento com custos explícitos — sem prometer substituir a previsão "
     "numérica nem medir economia de água não observada."),

    ("secao", "3 METODOLOGIA"),
    ("paragrafo",
     "O trabalho seguiu as etapas do processo de descoberta de conhecimento em bases de "
     "dados (KDD) (FAYYAD; PIATETSKY-SHAPIRO; SMYTH, 1996), resumidas na Figura 1. As "
     "subseções 3.1 a 3.6 correspondem, na ordem, às seis etapas do fluxograma."),
    ("legenda_figura", "Figura 1 – Fluxograma metodológico e correspondência com as subseções do método"),
    ("figura", "fig_fluxograma_v2.png"),
    ("fonte", "Fonte: Elaborada pelos autores (2026), com base em Fayyad, Piatetsky-Shapiro e Smyth (1996)."),

    ("subsecao", "3.1 Definição e coleta de dados"),
    ("paragrafo",
     "Os dados vêm do acervo histórico do Posto Meteorológico do Departamento de Engenharia "
     "de Biossistemas da ESALQ/USP, em Piracicaba-SP (ESALQ/USP, 2026). A base reúne "
     "registros diários de precipitação (mm) e temperatura média do ar (°C) de 1º de janeiro "
     "de 1917 a 30 de abril de 2024. Cada ano tem 365 registros, ou seja, o dia 29 de "
     "fevereiro não consta da base; o calendário de trabalho é, portanto, o ano de 365 "
     "dias, e o mês de cada registro foi derivado do dia do ano nesse calendário. "
     "Reconstruída a grade completa ano × dia do ano, a base tem 39.175 registros. A "
     "precipitação variou de 0,0 a 139,1 mm, sem valores negativos; os eventos extremos "
     "foram mantidos, por representarem tempestades reais."),

    ("subsecao", "3.2 Limpeza dos dados"),
    ("paragrafo",
     "Faltam 352 observações de precipitação (0,9%) e 750 de temperatura (1,9%), "
     "concentradas em blocos longos no início dos anos 1970: até 184 dias consecutivos sem "
     "precipitação e 462 sem temperatura. Quatro picos isolados de temperatura, com salto "
     "de pelo menos 10 °C em relação aos dias vizinhos, foram tratados como erro de "
     "leitura e marcados como ausentes. Nenhum valor foi imputado. Preencher lacunas de "
     "meses com o último valor observado criaria dias artificiais e inflaria modelos como "
     "a persistência, que repetem o dia anterior. Em vez disso, toda linha cuja janela de "
     "variáveis ou cujo alvo continha ausência foi excluída da modelagem: 868 linhas, "
     "restando 38.307 dias completos. As ausências estão todas antes de 2015, de modo que "
     "validação e teste não foram afetados."),

    ("subsecao", "3.3 Criação de variáveis"),
    ("paragrafo",
     "O problema foi formulado como classificação binária supervisionada. O alvo é a "
     "ocorrência de chuva no dia seguinte: vale 1 se a precipitação observada em t+1 for "
     "de pelo menos 0,1 mm e 0 caso contrário. Como o tempo de hoje e dos dias anteriores "
     "carrega informação sobre a continuidade dos sistemas de chuva e o aquecimento local "
     "(WILKS, 2011), foram criadas 12 variáveis preditoras observadas até o dia t, "
     "listadas na Tabela 1 com nomes físicos, sem os nomes internos do código. Nenhuma "
     "variável usa informação de t+1. Na análise de sensibilidade de alvo, o mesmo "
     "procedimento foi repetido com alvos de pelo menos 1, 5 e 10 mm em t+1."),
    ("legenda_tabela", "Tabela 1 – Variáveis preditoras (observadas até o dia t) e variável-alvo (dia t+1)"),
    ("tabela", "variaveis"),
    ("fonte", "Fonte: Elaborada pelos autores (2026)."),

    ("subsecao", "3.4 Divisão cronológica"),
    ("paragrafo",
     "Em séries temporais, embaralhar os dias contamina a avaliação, porque o futuro passa "
     "a informar o passado (BERGMEIR; BENÍTEZ, 2012). A divisão foi, portanto, "
     "estritamente cronológica: sub-treino de 1917 a 2014 (34.903 dias), validação "
     "temporal de 2015 a 2019 (1.825 dias), usada somente para escolher o limiar de "
     "decisão e examinar hiperparâmetros, e teste independente de 2020 a 2024 (1.579 dias, "
     "dos quais 485 chuvosos). Para o teste, os modelos foram retreinados com todo o "
     "período até 2019 (36.728 dias). A frequência de dias chuvosos foi estável entre os "
     "períodos: 31,6% no sub-treino, 32,1% na validação e 30,7% no teste."),

    ("subsecao", "3.5 Comparação de modelos"),
    ("paragrafo",
     "Foram comparados sete modelos, em Python com a biblioteca scikit-learn (PEDREGOSA et "
     "al., 2011). Como referências clássicas: o classificador majoritário, que sempre "
     "prevê o dia seco; a climatologia mensal, probabilidade histórica de chuva em t+1 "
     "para cada mês, estimada só no treino; a persistência determinística, que repete a "
     "ocorrência de chuva do dia t; e a cadeia de Markov mensal de primeira ordem, "
     "probabilidade de chuva em t+1 dado o mês e a ocorrência em t, também estimada só no "
     "treino (STERN; COE, 1984). Como modelos de aprendizado de máquina: regressão "
     "logística com padronização ajustada no treino, Random Forest (BREIMAN, 2001) com 300 "
     "árvores e profundidade máxima 12, e HistGradientBoosting com 300 iterações, "
     "profundidade máxima 8 e taxa de aprendizado 0,05. A sensibilidade a hiperparâmetros "
     "foi examinada na validação, variando três hiperparâmetros de cada modelo de árvores "
     "em três valores. Também foram treinados modelos especializados por estação, chuvosa "
     "(outubro a março) e seca (abril a setembro), comparados ao modelo global avaliado "
     "dentro de cada estação."),

    ("subsecao", "3.6 Interpretação e decisão"),
    ("paragrafo",
     "Como há mais dias secos do que chuvosos, a acurácia isolada engana (HE; GARCIA, "
     "2009). Os modelos foram comparados por ROC-AUC, área sob a curva precisão–revocação "
     "(PR-AUC), escore de Brier e seu ganho de habilidade frente à climatologia (WILKS, "
     "2011), além de sensibilidade, precisão e F1. Intervalos de confiança de 95% para a "
     "ROC-AUC foram obtidos por bootstrap com 2.000 reamostragens dos dias de teste. Para "
     "cada modelo probabilístico, o limiar de decisão foi escolhido na validação como o "
     "que maximiza o F1, com a mesma regra para todos, e só então aplicado ao teste. Como "
     "o limiar ótimo depende da razão custo–perda de cada produtor (MURPHY, 1977; ELKAN, "
     "2001), também são apresentados cenários de limiar com suas consequências por 100 "
     "dias. A importância das variáveis foi medida por permutação no teste, pela queda "
     "média na ROC-AUC ao embaralhar cada variável (20 repetições)."),

    ("secao", "4 RESULTADOS E DISCUSSÃO"),
    ("subsecao", "4.1 A série secular e a climatologia de Piracicaba"),
    ("paragrafo",
     "Piracicaba tem estação seca e chuvosa bem definidas (Figura 2). A frequência de dias "
     "com chuva varia de 56,3% em janeiro e 52,6% em fevereiro a 13,5% em julho e 14,4% em "
     "agosto. A precipitação média diária acompanha o mesmo ciclo, de 7,5 mm em janeiro a "
     "1,0 mm em julho, e a temperatura média mensal, de 24,7 °C em fevereiro a 17,6 °C em "
     "julho. Em média, são 113 dias chuvosos por ano, com desvio-padrão de 27 dias, e "
     "precipitação anual média de 1.293 mm, com desvio-padrão de 236 mm (Figura 3)."),
    ("legenda_figura", "Figura 2 – Climatologia mensal de Piracicaba (1917–2024): frequência de dias com chuva e temperatura média"),
    ("figura", "fig_eda_climatologia_mensal.png"),
    ("fonte", "Fonte: Elaborada pelos autores (2026) a partir de ESALQ/USP (2026)."),
    ("paragrafo",
     "Ao longo do século, a precipitação anual não apresentou tendência significativa "
     "(+10 mm por década, p = 0,17), nem o número de dias chuvosos (+1,5 dia por década, "
     "p = 0,07). A temperatura média anual, porém, subiu cerca de 0,16 °C por década "
     "(p < 0,001), resultado que deve ser lido com cautela, pois mudanças de instrumento, "
     "de entorno e urbanização também afetam séries longas de estação única. Para a "
     "previsão de curto prazo, o ponto central é a memória da série: a autocorrelação da "
     "ocorrência de chuva é de 0,40 no lag 1 e 0,23 no lag 2, e a autocorrelação parcial "
     "cai para cerca de 0,08 já no lag 2 (Figura 4). A memória útil é curta e concentrada "
     "no dia anterior — o que antecipa por que um modelo de Markov de primeira ordem é um "
     "concorrente forte e por que defasagens longas pouco acrescentam."),
    ("legenda_figura", "Figura 3 – Série anual (1917–2024): precipitação total, dias com chuva e temperatura média"),
    ("figura", "fig_eda_serie_anual.png"),
    ("fonte", "Fonte: Elaborada pelos autores (2026) a partir de ESALQ/USP (2026)."),
    ("legenda_figura", "Figura 4 – Autocorrelação (ACF) e autocorrelação parcial (PACF) da precipitação diária e da ocorrência de chuva"),
    ("figura", "fig_acf_pacf.png"),
    ("fonte", "Fonte: Elaborada pelos autores (2026). Linhas tracejadas: limites aproximados de 95% sob ruído branco."),

    ("subsecao", "4.2 Desempenho preditivo: aprendizado de máquina contra os baselines clássicos"),
    ("paragrafo",
     "A Tabela 2 e a Figura 5 resumem o teste independente. Random Forest e "
     "HistGradientBoosting empataram em ROC-AUC (0,781; intervalos de confiança de 95% de "
     "0,757–0,805 e 0,756–0,804, respectivamente; a diferença pareada teve intervalo de "
     "−0,004 a +0,005, que inclui o zero). Não há, portanto, base para declarar um vencedor "
     "entre eles; o Random Forest é adotado como modelo principal por apresentar o maior "
     "F1 com o limiar calibrado, e o HistGradientBoosting, por treinar cerca de dez vezes "
     "mais rápido, com calibração equivalente. O resultado que mais importa é outro: a "
     "cadeia de Markov mensal atingiu ROC-AUC de 0,771, apenas cerca de 0,01 abaixo dos "
     "modelos de árvores. A climatologia mensal, sem nenhuma informação do dia, já alcança "
     "0,718, e a persistência determinística, 0,689. Em escore de Brier, o ganho de "
     "habilidade frente à climatologia foi de 9,9% para os dois modelos de árvores e de "
     "8,0% para o Markov. Ou seja, boa parte da discriminação global vem da sazonalidade e "
     "da ocorrência do dia anterior; o aprendizado de máquina acrescenta um ganho real, "
     "porém modesto, sobre o melhor modelo clássico."),
    ("legenda_tabela", "Tabela 2 – Desempenho no teste independente (2020–2024): limiar padrão de 0,50 e limiar calibrado na validação (2015–2019)"),
    ("tabela", "resultados"),
    ("fonte", "Fonte: Elaborada pelos autores (2026). Persistência e majoritário não têm probabilidade nem limiar."),
    ("paragrafo",
     "Com o limiar padrão de 0,50, a persistência ainda apresenta o maior F1 (0,568), à "
     "frente do Markov (0,557) e do Random Forest (0,545), porque os modelos probabilísticos "
     "são conservadores nesse corte: detectam menos da metade dos dias chuvosos, embora com "
     "precisão maior. É a calibração do limiar, com a mesma regra para todos, que inverte o "
     "quadro — e é por isso que comparar um modelo calibrado com a persistência sem limiar, "
     "como se fazia antes, era uma comparação injusta. A regressão logística ficou atrás "
     "em discriminação (ROC-AUC de 0,758), mas à frente da climatologia, indicando que "
     "parte do sinal é linear e o restante, capturado pelas árvores, é interação entre "
     "chuva recente, temperatura e época do ano."),
    ("legenda_figura", "Figura 5 – Curvas ROC no teste independente (2020–2024) e ponto operacional da persistência"),
    ("figura", "fig_roc_v2.png"),
    ("fonte", "Fonte: Elaborada pelos autores (2026)."),

    ("subsecao", "4.3 Calibração, limiar de decisão e consequências no campo"),
    ("paragrafo",
     "As probabilidades dos modelos de árvores são razoavelmente bem calibradas: na curva "
     "de confiabilidade (Figura 6), a frequência observada de chuva acompanha a "
     "probabilidade prevista, com leve subestimação nas probabilidades altas. Depois de "
     "mais de dez dias secos, choveu em 9,6% dos dias seguintes e o modelo previu, em "
     "média, 10,7% — calibração boa justamente na situação em que a decisão de irrigar é "
     "mais crítica. Quando choveu no dia t, choveu de novo em t+1 em 56,8% dos casos, "
     "número que resume a força da persistência em Piracicaba."),
    ("legenda_figura", "Figura 6 – Curva de confiabilidade das probabilidades previstas no teste (2020–2024)"),
    ("figura", "fig_calibracao.png"),
    ("fonte", "Fonte: Elaborada pelos autores (2026)."),
    ("paragrafo",
     "Na validação, o limiar que maximiza o F1 foi 0,26 para Random Forest, "
     "HistGradientBoosting e Markov. Aplicado ao teste, esse limiar faz o Random Forest "
     "detectar 82,7% dos dias chuvosos, com precisão de 47,7% e F1 de 0,605 (Figura 7). "
     "Traduzindo para a operação: a cada 100 dias, a regra manda suspender a irrigação em "
     "53 dias, dos quais 25 são suspensões corretas e 28, indevidas, e deixa passar 5 dias "
     "de chuva sem suspensão. Em janeiro e fevereiro, meses em que chove em mais da metade "
     "dos dias, a regra suspende em praticamente todos os dias secos. F1 máximo não é, "
     "portanto, critério operacional suficiente. A Tabela 3 apresenta cenários: quem teme "
     "mais o déficit hídrico (cultura em estádio sensível, solo com pouca reserva) deve "
     "usar limiar alto, suspendendo raramente e com precisão de 62,6% no corte de 0,50; "
     "quem teme mais o desperdício de água e energia pode aceitar o limiar de 0,26, "
     "trocando suspensões indevidas por poucas chuvas perdidas. O limiar é uma escolha de "
     "custo do produtor, não uma constante do modelo (MURPHY, 1977; ELKAN, 2001)."),
    ("legenda_figura", "Figura 7 – Matrizes de confusão no teste (2020–2024) com o limiar calibrado de 0,26"),
    ("figura", "fig_matrizes_v2.png"),
    ("fonte", "Fonte: Elaborada pelos autores (2026)."),
    ("legenda_tabela", "Tabela 3 – Cenários de limiar de decisão do Random Forest no teste (2020–2024) e consequências por 100 dias"),
    ("tabela", "cenarios"),
    ("fonte", "Fonte: Elaborada pelos autores (2026)."),

    ("subsecao", "4.4 Estação do ano, hiperparâmetros e definição do alvo"),
    ("paragrafo",
     "Modelos especializados por estação não melhoraram o desempenho. Na estação chuvosa "
     "(outubro a março, 45,6% de dias chuvosos no teste), a ROC-AUC dentro da estação foi "
     "de 0,693 para o modelo global e 0,686 para o especializado, no Random Forest; na "
     "estação seca (14,7% de dias chuvosos), 0,725 contra 0,719. O HistGradientBoosting "
     "mostrou o mesmo padrão. Dois fatos se destacam. Primeiro, o modelo global já usa a "
     "época do ano como variável, de modo que separar as estações só reduz o tamanho do "
     "treino. Segundo, a discriminação dentro de cada estação (0,69–0,73) é bem menor que "
     "a global (0,78): grande parte do desempenho global é separar verão de inverno, tarefa "
     "que a climatologia já faz. É dentro da estação, onde a decisão realmente acontece, "
     "que a previsão é difícil — padrão coerente com a variação sazonal de acurácia "
     "relatada por Esteves, Rolim e Ferraudo (2019) para o Brasil."),
    ("paragrafo",
     "A sensibilidade a hiperparâmetros, avaliada na validação, foi baixa. No Random "
     "Forest, variar número de árvores (100, 300, 600), profundidade máxima (8, 12, 20) e "
     "tamanho mínimo de folha (1, 5, 20) moveu a ROC-AUC entre 0,784 e 0,791. No "
     "HistGradientBoosting, variar iterações (100, 300, 600), taxa de aprendizado (0,03, "
     "0,05, 0,10) e profundidade (3, 5, 8) moveu a ROC-AUC entre 0,790 e 0,793. Não há "
     "ganho de ajuste fino a explorar com estas variáveis; o teto de desempenho é imposto "
     "pela informação disponível — chuva e temperatura de uma estação — e não pela "
     "configuração dos algoritmos."),
    ("paragrafo",
     "Ao elevar o alvo para chuvas agronomicamente mais relevantes, a discriminação se "
     "manteve e a persistência desabou (Tabela 4). Para chuva de pelo menos 5 mm em t+1 "
     "(16,8% dos dias de teste), a ROC-AUC foi de 0,770 no Random Forest e 0,775 no "
     "HistGradientBoosting, contra 0,622 da persistência; para pelo menos 10 mm (11,1% dos "
     "dias), 0,770 e 0,781, contra 0,606. O preço é a precisão com limiar calibrado, que "
     "cai de 47,7% no alvo de 0,1 mm para cerca de 32% em 5 mm e 27% em 10 mm, porque o "
     "evento fica mais raro. A leitura prática é que o modelo distingue bem dias com chuva "
     "útil de dias sem, mas acertar o dia exato de uma chuva forte, só com o histórico "
     "local, gera muitos falsos alarmes — o que reforça o uso da probabilidade como sinal "
     "de adiamento curto e reavaliação, e não como garantia de lâmina."),
    ("legenda_tabela", "Tabela 4 – Sensibilidade do alvo: desempenho no teste (2020–2024) para limiares de chuva em t+1"),
    ("tabela", "alvos"),
    ("fonte", "Fonte: Elaborada pelos autores (2026). Precisão com limiar calibrado na validação para cada alvo."),

    ("subsecao", "4.5 Importância das variáveis"),
    ("paragrafo",
     "A importância por permutação no Random Forest (Figura 8) mostra um modelo ancorado em "
     "três sinais: a chuva do dia t, cuja permutação derruba a ROC-AUC em 0,117, a "
     "temperatura média em t (0,034) e o dia do ano (0,017), seguidos pela temperatura "
     "média de três dias (0,012). As defasagens de chuva de 2, 3 e 7 dias e o acumulado de "
     "sete dias têm importância próxima de zero. O HistGradientBoosting apresenta o mesmo "
     "ordenamento, com pesos ainda maiores para chuva e temperatura do dia. Fisicamente, o "
     "resultado é coerente: a continuidade dos sistemas de chuva de um dia para o outro e o "
     "aquecimento associado à umidade e à nebulosidade carregam quase todo o sinal "
     "disponível em uma estação de superfície, e a memória além de um dia, como mostrou a "
     "autocorrelação parcial, é pequena."),
    ("legenda_figura", "Figura 8 – Importância das variáveis por permutação no Random Forest (queda média na ROC-AUC, teste 2020–2024)"),
    ("figura", "fig_importancia_rf_v2.png"),
    ("fonte", "Fonte: Elaborada pelos autores (2026). Barras de erro: desvio-padrão entre 20 permutações."),

    ("subsecao", "4.6 Discussão frente à literatura e limitações"),
    ("paragrafo",
     "A ROC-AUC de 0,781 obtida em Piracicaba está dentro da faixa de Ejike, Ndzi e Shakir "
     "(2025) para ocorrência de chuva no dia seguinte com dados locais — 0,686 em sítio "
     "tropical e 0,688 a 0,852 em sítios temperados —, acima do sítio tropical e dos "
     "temperados mais difíceis, abaixo do melhor sítio temperado. As ressalvas de "
     "comparação são o período curto daquele estudo, a definição de dia chuvoso e as "
     "variáveis adicionais (pressão, umidade, vento) que aqui não existem. Trabalhos que "
     "preveem quantidade de chuva com redes recorrentes (POORNIMA; PUSHPALATHA, 2019; "
     "BARRERA-ANIMAS et al., 2022) medem outra tarefa e não servem de régua numérica; "
     "servem para indicar que arquiteturas de sequência poderiam ser testadas, embora a "
     "memória curta da série e o empate entre árvores sugiram ganho limitado sem variáveis "
     "novas. O valor econômico potencial segue a lógica de Cai, Hejazi e Wang (2011) e Cao "
     "et al. (2019), mas não foi medido aqui: nenhuma economia de água ou energia é "
     "afirmada, apenas a qualidade da probabilidade e as consequências da regra por 100 "
     "dias."),
    ("paragrafo",
     "As limitações são claras. Primeiro, uma única estação e duas variáveis: pressão "
     "atmosférica, umidade, vento e dados de previsão numérica (BAUER; THORPE; BRUNET, "
     "2015; SCHULTZ et al., 2021) provavelmente elevariam a habilidade, sobretudo dentro da "
     "estação chuvosa. Segundo, o calendário de 365 dias e as ausências históricas foram "
     "tratados por exclusão, ao custo de descartar 868 dias de treino. Terceiro, o alvo de "
     "ocorrência não mede chuva efetiva nem o estado do solo; a regra de adiamento precisa "
     "ser combinada ao balanço hídrico da cultura (ALLEN et al., 1998) antes de uso "
     "operacional. Quarto, o teste cobre 2020–2024 em um único local; a generalização para "
     "outros climas e períodos exige validação externa. Por fim, a decisão foi avaliada "
     "por dia isolado, sem simular a sequência de irrigações ao longo de um ciclo de "
     "cultura, que é onde o custo acumulado dos erros se realiza."),

    ("secao", "5 CONCLUSÕES"),
    ("paragrafo",
     "Este trabalho perguntou se, com apenas precipitação e temperatura de uma estação, o "
     "aprendizado de máquina prevê a chuva do dia seguinte melhor que os modelos clássicos, "
     "a ponto de sustentar a suspensão preventiva da irrigação. Com um século de dados de "
     "Piracicaba e validação estritamente temporal, a resposta é sim, por pouco: Random "
     "Forest e HistGradientBoosting empataram em ROC-AUC de 0,781 no teste, cerca de 0,01 "
     "acima da cadeia de Markov mensal e bem acima da climatologia e da persistência "
     "determinística."),
    ("paragrafo",
     "Com limiar escolhido na validação, o modelo detecta 82,7% dos dias chuvosos com "
     "precisão de 47,7%, e a discriminação se mantém para chuvas de pelo menos 5 e 10 mm. "
     "O limiar de suspensão, porém, é uma escolha de custo de cada produtor: limiares "
     "baixos trocam muitas suspensões indevidas por poucas chuvas perdidas, e limiares "
     "altos fazem o inverso. Modelos por estação e ajuste fino de hiperparâmetros não "
     "melhoraram o desempenho; o teto é a informação local disponível."),
    ("paragrafo",
     "Como trabalhos futuros, recomenda-se incorporar pressão, umidade, vento e saídas de "
     "previsão numérica do tempo, validar a regra em outros locais e períodos, acoplá-la "
     "ao balanço hídrico de uma cultura ao longo do ciclo e medir, em campo ou em simulação "
     "agronômica, a água e a energia efetivamente economizadas. Só essa última etapa "
     "transforma habilidade preditiva em benefício demonstrado."),

    ("secao", "DISPONIBILIDADE DE DADOS E CÓDIGO"),
    ("paragrafo",
     "Os dados, o código de análise, as tabelas e as figuras deste trabalho estão "
     "disponíveis em https://github.com/percegd/previsao-de-chuva-ESALQ. As versões das "
     "bibliotecas utilizadas estão fixadas no repositório para reprodutibilidade dos "
     "números apresentados."),
]

REFERENCIAS = [
    "ALLEN, R. G. et al. Crop evapotranspiration: guidelines for computing crop water requirements. Roma: FAO, 1998. (FAO Irrigation and Drainage Paper, 56).",
    "BARRERA-ANIMAS, A. Y. et al. Rainfall prediction: a comparative analysis of modern machine learning algorithms for time-series forecasting. Machine Learning with Applications, v. 7, 100204, 2022. DOI: 10.1016/j.mlwa.2021.100204.",
    "BAUER, P.; THORPE, A.; BRUNET, G. The quiet revolution of numerical weather prediction. Nature, v. 525, n. 7567, p. 47-55, 2015. DOI: 10.1038/nature14956.",
    "BERGMEIR, C.; BENÍTEZ, J. M. On the use of cross-validation for time series predictor evaluation. Information Sciences, v. 191, p. 192-213, 2012. DOI: 10.1016/j.ins.2011.12.028.",
    "BREIMAN, L. Random Forests. Machine Learning, v. 45, n. 1, p. 5-32, 2001. DOI: 10.1023/A:1010933404324.",
    "CAI, X.; HEJAZI, M. I.; WANG, D. Value of probabilistic weather forecasts: assessment by real-time optimization of irrigation scheduling. Journal of Water Resources Planning and Management, v. 137, n. 5, p. 391-403, 2011. DOI: 10.1061/(ASCE)WR.1943-5452.0000126.",
    "CAO, J. et al. Irrigation scheduling of paddy rice using short-term weather forecast data. Agricultural Water Management, v. 213, p. 714-723, 2019. DOI: 10.1016/j.agwat.2018.10.046.",
    "CARVALHO, A. L. de et al. Impacts of extreme climate events on Brazilian agricultural production. Sustentabilidade em Debate, v. 11, n. 3, p. 197-210, 2020. DOI: 10.18472/SustDeb.v11n3.2020.33814.",
    "DA SILVA, S. T. et al. Rainfall forecast in Brazil using machine learning. Chaos, v. 35, n. 7, 073116, 2025. DOI: 10.1063/5.0259222.",
    "EJIKE, O.; NDZI, D.; SHAKIR, M. Z. Comparative study of machine learning-based rainfall prediction in tropical and temperate climates. Climate, v. 13, n. 8, 167, 2025. DOI: 10.3390/cli13080167.",
    "ELKAN, C. The foundations of cost-sensitive learning. In: INTERNATIONAL JOINT CONFERENCE ON ARTIFICIAL INTELLIGENCE, 17., 2001, Seattle. Proceedings [...]. San Francisco: Morgan Kaufmann, 2001. p. 973-978.",
    "ESALQ/USP. Série histórica diária do Posto Meteorológico. Piracicaba: Departamento de Engenharia de Biossistemas, Escola Superior de Agricultura \"Luiz de Queiroz\", Universidade de São Paulo, 2026.",
    "ESTEVES, J. T.; ROLIM, G. de S.; FERRAUDO, A. S. Rainfall prediction methodology with binary multilayer perceptron neural networks. Climate Dynamics, v. 52, n. 3-4, p. 2319-2331, 2019. DOI: 10.1007/s00382-018-4252-x.",
    "FAYYAD, U.; PIATETSKY-SHAPIRO, G.; SMYTH, P. The KDD process for extracting useful knowledge from volumes of data. Communications of the ACM, v. 39, n. 11, p. 27-34, 1996. DOI: 10.1145/240455.240464.",
    "FERERES, E.; SORIANO, M. A. Deficit irrigation for reducing agricultural water use. Journal of Experimental Botany, v. 58, n. 2, p. 147-159, 2007. DOI: 10.1093/jxb/erl165.",
    "GEIRINHAS, J. L. et al. Recent increasing frequency of compound summer drought and heatwaves in Southeast Brazil. Environmental Research Letters, v. 16, n. 3, 034036, 2021. DOI: 10.1088/1748-9326/abe0eb.",
    "HE, H.; GARCIA, E. A. Learning from imbalanced data. IEEE Transactions on Knowledge and Data Engineering, v. 21, n. 9, p. 1263-1284, 2009. DOI: 10.1109/TKDE.2008.239.",
    "HERNÁNDEZ, E. et al. Rainfall prediction: a deep learning approach. In: HYBRID ARTIFICIAL INTELLIGENT SYSTEMS, 2016. Lecture Notes in Computer Science, v. 9648. Cham: Springer, 2016. p. 151-162. DOI: 10.1007/978-3-319-32034-2_13.",
    "JAMES, G. et al. An introduction to statistical learning: with applications in Python. Cham: Springer Nature, 2023.",
    "KAMILARIS, A.; KARTAKOULLIS, A.; PRENAFETA-BOLDÚ, F. X. A review on the practice of big data analysis in agriculture. Computers and Electronics in Agriculture, v. 143, p. 23-37, 2017. DOI: 10.1016/j.compag.2017.09.037.",
    "LESK, C.; ROWHANI, P.; RAMANKUTTY, N. Influence of extreme weather disasters on global crop production. Nature, v. 529, n. 7584, p. 84-87, 2016. DOI: 10.1038/nature16467.",
    "LIAKOS, K. G. et al. Machine learning in agriculture: a review. Sensors, v. 18, n. 8, 2674, 2018. DOI: 10.3390/s18082674.",
    "MURPHY, A. H. The value of climatological, categorical and probabilistic forecasts in the cost-loss ratio situation. Monthly Weather Review, v. 105, n. 7, p. 803-816, 1977. DOI: 10.1175/1520-0493(1977)105<0803:TVOCCA>2.0.CO;2.",
    "PEDREGOSA, F. et al. Scikit-learn: machine learning in Python. Journal of Machine Learning Research, v. 12, p. 2825-2830, 2011.",
    "PEREIRA, L. S.; CORDERY, I.; IACOVIDES, I. Improved indicators of water use performance and productivity for sustainable water conservation and saving. Agricultural Water Management, v. 108, p. 39-51, 2012. DOI: 10.1016/j.agwat.2011.08.022.",
    "POORNIMA, S.; PUSHPALATHA, M. Prediction of rainfall using intensified LSTM based recurrent neural network with weighted linear units. Atmosphere, v. 10, n. 11, 668, 2019. DOI: 10.3390/atmos10110668.",
    "RAY, D. K. et al. Climate variation explains a third of global crop yield variability. Nature Communications, v. 6, 5989, 2015. DOI: 10.1038/ncomms6989.",
    "SCHULTZ, M. G. et al. Can deep learning beat numerical weather prediction? Philosophical Transactions of the Royal Society A, v. 379, n. 2194, 20200097, 2021. DOI: 10.1098/rsta.2020.0097.",
    "STERN, R. D.; COE, R. A model fitting analysis of daily rainfall data. Journal of the Royal Statistical Society: Series A, v. 147, n. 1, p. 1-18, 1984. DOI: 10.2307/2981736.",
    "WILKS, D. S. Statistical methods in the atmospheric sciences. 3. ed. Oxford: Academic Press, 2011.",
    "WOLFERT, S. et al. Big data in smart farming: a review. Agricultural Systems, v. 153, p. 69-80, 2017. DOI: 10.1016/j.agsy.2016.11.023.",
    "ZAMPIERI, M. et al. Wheat yield loss attributable to heat waves, drought and water excess at the global, national and subnational scales. Environmental Research Letters, v. 12, n. 6, 064008, 2017. DOI: 10.1088/1748-9326/aa723b.",
]

TABELAS = {
    "variaveis": (
        ["Variável", "Descrição e justificativa"],
        [
            ["Chuva no dia t (mm)", "Precipitação observada no dia da decisão; principal sinal de continuidade dos sistemas de chuva."],
            ["Temperatura média em t (°C)", "Temperatura média diária do ar no dia t; associada a umidade, nebulosidade e massas de ar."],
            ["Chuva em t−1, t−2, t−3 e t−7 (mm)", "Precipitação defasada, capturando a memória recente e semanal da série."],
            ["Temperatura em t−1 e t−2 (°C)", "Temperatura defasada, refletindo a inércia térmica."],
            ["Chuva acumulada em 7 dias (mm)", "Soma da precipitação de t−6 a t; umidade antecedente do ambiente."],
            ["Temperatura média de 3 dias (°C)", "Média de t−2 a t; tendência térmica recente."],
            ["Dia do ano (1–365) e mês (1–12)", "Posição no ciclo anual; sazonalidade entre estação seca e chuvosa."],
            ["Alvo: chuva em t+1 ≥ 0,1 mm", "Variável binária prevista: 1 se chover no dia seguinte; 0 caso contrário."],
        ],
    ),
    "resultados": (
        ["Modelo", "ROC-AUC", "PR-AUC", "Brier", "F1 (0,50)", "Limiar cal.", "Sens. cal.", "Prec. cal.", "F1 cal."],
        [
            ["Random Forest", "0,781", "0,608", "0,168", "0,545", "0,26", "82,7%", "47,7%", "0,605"],
            ["HistGradientBoosting", "0,781", "0,611", "0,168", "0,529", "0,26", "81,2%", "47,7%", "0,601"],
            ["Markov mensal", "0,771", "0,568", "0,172", "0,557", "0,26", "75,9%", "48,4%", "0,591"],
            ["Regressão logística", "0,758", "0,594", "0,176", "0,412", "0,29", "80,6%", "44,9%", "0,577"],
            ["Climatologia mensal", "0,718", "0,488", "0,186", "0,428", "0,25", "76,9%", "45,6%", "0,573"],
            ["Persistência", "0,689", "0,456", "0,265", "0,568", "—", "56,9%", "56,8%", "0,568"],
            ["Majoritário", "0,500", "0,307", "0,307", "0,000", "—", "0,0%", "—", "0,000"],
        ],
    ),
    "cenarios": (
        ["Limiar", "Sensibilidade", "Precisão", "F1", "Suspensões/100 dias", "Corretas", "Indevidas", "Chuvas perdidas"],
        [
            ["0,20", "87,6%", "44,8%", "0,593", "60,0", "26,9", "33,1", "3,8"],
            ["0,26 (calibrado)", "82,7%", "47,7%", "0,605", "53,3", "25,4", "27,9", "5,3"],
            ["0,35", "70,3%", "51,4%", "0,594", "42,0", "21,6", "20,4", "9,1"],
            ["0,50", "48,2%", "62,6%", "0,545", "23,7", "14,8", "8,9", "15,9"],
        ],
    ),
    "alvos": (
        ["Alvo em t+1", "Frequência no teste", "ROC-AUC RF", "ROC-AUC HGB", "ROC-AUC persistência", "Precisão cal. RF", "Precisão cal. HGB"],
        [
            ["≥ 0,1 mm", "30,7%", "0,781", "0,781", "0,689", "47,7%", "47,7%"],
            ["≥ 1 mm", "24,6%", "0,762", "0,765", "0,653", "40,0%", "39,8%"],
            ["≥ 5 mm", "16,8%", "0,770", "0,775", "0,622", "31,6%", "31,1%"],
            ["≥ 10 mm", "11,1%", "0,770", "0,781", "0,606", "27,5%", "28,0%"],
        ],
    ),
}
