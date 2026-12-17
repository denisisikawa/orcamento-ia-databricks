# Orçamento com IA no Databricks
Laboratório de FP&A com dados 100% sintéticos, sem dados de empregador ou credenciais.

**Pergunta de demonstração:** por que Software ultrapassou o orçamento em julho de 2026?

| Software | Orçado | Realizado | Desvio |
|---|---:|---:|---:|
| Julho | R$ 46.000 | R$ 105.400 | R$ 59.400 desfavorável |
| Janeiro a setembro | R$ 414.000 | R$ 505.200 | R$ 91.200 desfavorável |

Em julho, a implantação pontual de ERP explica R$ 45.000 (PRJ-073). CRM explica R$ 8.400 em volume e reajuste (CTR-072), e Microsoft 365 explica R$ 6.000 em novas licenças (CHG-071).

- [Notebook](Orcamento-IA-Databricks.ipynb): tabela por item, três bridges (item, efeitos e meses), resposta calculada e conversa opcional com `ai_query`.
- [CSV](data/base_orcamento.csv): 210 linhas; orçamento de janeiro a dezembro, realizado de janeiro a setembro. O quarto trimestre não recebe realizado zero.
- As causas vêm das notas sintéticas, não de suposições do modelo. SQL/Python calculam; a IA explica. Efeito de quantidade usa preço orçado; efeito de preço usa quantidade realizada. Dados reais exigiriam validação humana e fontes autorizadas.

## Rodar no Databricks Free Edition
1. Em **Workspace → Create → Git folder**, cole `https://github.com/denisisikawa/orcamento-ia-databricks.git`, provedor **GitHub**, e clique **Create**. Veja a [documentação oficial](https://docs.databricks.com/aws/en/repos/git-operations-with-repos).
2. Abra **Orcamento-IA-Databricks.ipynb**, selecione **Serverless** e clique **Run all**. O notebook procura o CSV local da pasta e, se necessário, tenta o Raw do GitHub.
3. Para a resposta por IA, copie o nome de um endpoint de chat disponível em seu workspace para o campo `modelo_ia` e rode as duas últimas células de código. Sem endpoint, o notebook entrega o resumo baseado nas evidências.
4. Caso não utilize uma pasta Git, importe o notebook e deixe `fonte_csv` vazio para usar o Raw. Se a rede do Free Edition bloquear esse acesso, adicione o CSV como arquivo do workspace e informe o caminho absoluto `/Workspace/…/base_orcamento.csv`.

A execução de `ai_query` depende do modelo, das permissões e da cota da conta. Não há uso obrigatório de Unity Ontology, Genie, credenciais no código ou tabelas persistentes.
