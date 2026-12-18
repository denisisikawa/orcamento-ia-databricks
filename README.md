# Orçamento com IA no Databricks · Parte 1

[English below](#ai-assisted-budget-variance-in-databricks--part-1) · [Comentário para CFO / CFO commentary](#comentário-para-cfo--cfo-commentary)
**Comece por / Start with:** [Comentario-Executivo.ipynb](Comentario-Executivo.ipynb). Na última célula, copie o título e o parágrafo; as referências ficam à parte. Selecione `idioma` (`PT-BR` ou `EN`). / Copy the headline and paragraph from the final cell; references are shown separately. Select `idioma` (`PT-BR` or `EN`). Houve execuções nativas com dados sintéticos; os testes de regressão da versão atual simulam o endpoint. Após trocar o cenário, use **Run all** e confira o rótulo **Cenário usado**. / Native runs used synthetic data; current regression tests simulate the endpoint. After changing a scenario, select **Run all** and check **Scenario used**.

**Investigue uma pergunta / Investigate a question:** escolha `modo = Investigacao / Investigation`, escreva em `pergunta` e execute novamente. A IA recebe a série mensal do pacote e as evidências da bridge do mês selecionado. As causas documentadas valem só para o mês selecionado; nos demais, os totais sinalizam o desvio, mas não demonstram causa nem recorrência. O notebook formata os valores em reais. / Select this mode, enter a question in `pergunta` and rerun. The model receives the monthly series and bridge evidence for the selected month; documented causes apply only to the selected month. For other months, totals show the deviation but do not establish its cause or whether it recurs. The notebook formats amounts in BRL.

**Padrão de comunicação / Communication standard:** tom formal, linguagem clara e conclusão primeiro. Em Investigação, a resposta seleciona evidências específicas para a pergunta, em vez de repetir o resumo padrão. / Formal, plain language with the conclusion first. Investigation selects evidence for the question rather than repeating the default summary.

**Evidência nativa / Native evidence:** [Comentário CFO em inglês com uma nota removida / English CFO commentary with one note removed](results/cfo-missing-evidence-native.md). O total não muda: BRL 53.4k com suporte e BRL 6k sem causa documentada. / The total is unchanged: BRL 53.4k supported and BRL 6k with no documented cause.

Laboratório de FP&A com dados 100% sintéticos, sem dados de empregador ou credenciais. O caso separa o cálculo financeiro, o resumo baseado na fonte e o uso opcional de IA.

**Pergunta:** por que Software ultrapassou o orçamento em julho de 2026?

| Software | Orçado | Realizado | Desvio |
|---|---:|---:|---:|
| Julho | R$ 46.000 | R$ 105.400 | R$ 59.400 acima |
| Janeiro a setembro | R$ 414.000 | R$ 505.200 | R$ 91.200 acima |

A implantação de ERP foi pontual: R$ 45.000 (PRJ-073). Os outros R$ 14.400 vieram de CRM e Microsoft 365 (CTR-072 e CHG-071). Retirar a implantação de um cenário não representa economia realizada; serve para separar o que não deve ser recorrente no forecast.

## O que foi verificado

- [Notebook](Orcamento-IA-Databricks.ipynb): Python/pandas valida a base, compara orçamento e realizado e monta três pontes (item, efeitos e meses). O SQL é usado apenas para a chamada opcional a `ai_query`. Outubro a dezembro têm orçamento, não realizado zero.
- [CSV](data/base_orcamento.csv): 210 linhas sintéticas com orçamento de janeiro a dezembro e realizado de janeiro a setembro. A checagem é interna ao CSV; não é reconciliação do razão contábil.
- **Caso sem evidência:** a nota de Microsoft 365 é retirada só da cópia em memória. Software continua R$ 59.400 acima: R$ 53.400 com referências e R$ 6.000 em aberto, sem causa presumida.
- **IA opcional:** o endpoint recebe valores e referências. Ele sugere a ordem das evidências e a próxima verificação dentre ações permitidas. O notebook rejeita IDs inexistentes, omitidos ou repetidos e ações incompatíveis; os valores e notas finais vêm da base, não do modelo. Se não houver endpoint, evidência ou uma resposta válida, permanece o resumo calculado. A aprovação continua humana.

**Status:** cálculos, regras e tratamento de respostas inválidas testados localmente. A captura da execução inicial com `system.ai.gpt-oss-120b` mostra o rascunho com a ordem das evidências e a próxima verificação. O [notebook conversacional](https://github.com/denisisikawa/orcamento-ia-databricks/blob/26fc235175a896b1cf33f4f4de4698744632faee/Justificativa-Conversacional.ipynb) é distinto: suas verificações passaram localmente com respostas simuladas, mas a geração nativa de prosa ainda não foi confirmada. Não há uso de Unity Ontology nem atualização automática do forecast.

### Reproduzir os testes locais

```bash
python -m pip install pandas
python -m unittest discover -s tests -v
```

Os testes executam as células do notebook com os controles do Databricks simulados. Não consultam um modelo remoto.

## Prova reproduzível / Reproducible evidence

[Relatório interativo no portfólio / Interactive portfolio case](https://denisisikawa.github.io/business-science-lab/fpa-variance/) · [Resultado em JSON / Machine-readable results](results/part-one.json)

O comando abaixo executa localmente as mesmas células do notebook com o endpoint vazio, gera os dois cenários e registra os hashes do CSV e notebook. Os testes conferem que os valores permanecem iguais quando a nota é retirada e que o arquivo publicado continua reproduzível.

```bash
python tools/export_evidence.py --check
# After intentionally changing the synthetic inputs:
python tools/export_evidence.py
```

The JSON is a local, deterministic notebook export. It is not a Databricks endpoint response.

## Rodar no Databricks Free Edition

1. Na pasta Git existente, use **Pull** para obter a versão atual. Se ainda não tiver a pasta, abra **Workspace → Create → Git folder**, selecione GitHub e cole `https://github.com/denisisikawa/orcamento-ia-databricks.git`.
2. Abra **Orcamento-IA-Databricks**, use **Serverless** e clique em **Run all**. Se o CSV não for encontrado na pasta Git e o workspace bloquear o Raw, importe o CSV como arquivo de workspace e informe seu caminho absoluto em `fonte_csv`.
3. Com **Software** e **julho**, rode primeiro `caso=original`, depois `caso=sem_evidencia`. Compare o total e os itens em aberto.
4. Para testar o endpoint real, copie o nome de um modelo de chat disponível no **AI Playground** para `modelo_ia` e execute novamente. Confirme se aparece **Rascunho de IA** e se as referências e os valores batem. Não use dados do empregador.

## AI-assisted budget variance in Databricks · Part 1

This FP&A lab uses synthetic data only. It separates the calculation, source evidence and optional AI-assisted review.

**Business question:** why was software spending over budget in July 2026, and what should carry into the forecast?

| Software | Budget | Actual | Variance |
|---|---:|---:|---:|
| July | BRL 46,000 | BRL 105,400 | BRL 59,400 unfavorable |
| January to September | BRL 414,000 | BRL 505,200 | BRL 91,200 unfavorable |

The July bridge adds BRL 45,000 in one-time ERP implementation (PRJ-073), BRL 8,400 in CRM licenses and price increases (CTR-072), and BRL 6,000 in Microsoft 365 licenses (CHG-071). Removing the rollout from the recurring baseline does not represent realized savings.

- The [original notebook](Orcamento-IA-Databricks.ipynb) checks the synthetic data in Python/pandas and computes monthly and budget variances. The [CSV](data/base_orcamento.csv) has 210 rows, with budget from January through December and actuals through September. October through December do not have zero actuals; actuals are unavailable. This is an internal source-data check, not general-ledger reconciliation.
- In the **missing-evidence scenario**, the Microsoft 365 note is removed in memory. BRL 53,400 remain supported and BRL 6,000 remain unexplained. The total variance does not change.
- The initial `ai_query` run, shown in the Databricks capture, used `system.ai.gpt-oss-120b` to order source evidence and suggest a next check. The [conversational notebook](https://github.com/denisisikawa/orcamento-ia-databricks/blob/26fc235175a896b1cf33f4f4de4698744632faee/Justificativa-Conversacional.ipynb) is a separate version: the local tests used simulated responses; native generation of the prose has not been confirmed. Neither version updates the forecast automatically or uses Unity Ontology.

Open the [interactive portfolio case](https://denisisikawa.github.io/business-science-lab/fpa-variance/) or the [reproducible output](results/part-one.json). The JSON is a local notebook export, not a model response.

```bash
python -m pip install pandas
python -m unittest discover -s tests -v
python tools/export_evidence.py --check
```

In Databricks Free Edition, pull the Git folder, select Serverless and run all cells. If the file is not found, set `fonte_csv` to the absolute path of an uploaded workspace copy of the synthetic CSV. Compare the `original` and `sem_evidencia` scenarios. To test the model in the conversational notebook, select an available chat model in AI Playground and paste its endpoint name into `modelo_ia`.

## Comentário para CFO / CFO commentary

**PT · Exemplo com dados sintéticos para slide executivo**

Em julho, a despesa com software somou R$ 105,4 mil, R$ 59,4 mil acima do orçamento. A implantação pontual do ERP respondeu por R$ 45 mil, ou 76% do desvio. Os R$ 14,4 mil restantes vieram do CRM (R$ 8,4 mil) e do Microsoft 365 (R$ 6 mil). Para o forecast, a recomendação é manter o ERP fora da base recorrente e confirmar com os responsáveis pelos contratos quais custos de licenças e reajustes permanecem antes de revisar a projeção.

**EN · Executive slide example using synthetic data**

July software spending totaled BRL 105.4k, BRL 59.4k above budget. The one-time ERP rollout accounted for BRL 45k, or 76% of the variance. CRM (BRL 8.4k) and Microsoft 365 (BRL 6k) explained the remaining BRL 14.4k. For the forecast, we recommend keeping the ERP rollout out of the recurring cost baseline and confirming which license and pricing changes will persist before revising the forecast.
