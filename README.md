# Orçamento com IA no Databricks · Parte 1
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

**Status:** cálculos, regras e tratamento de respostas inválidas testados localmente, com endpoint simulado. Uma execução nativa de `ai_query` no Databricks **não foi verificada**. Não há uso de Unity Ontology nem atualização automática do forecast neste laboratório.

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
