# Evidência: comentário CFO sem uma nota de suporte / Evidence: CFO commentary with a missing supporting note

[English](#en) · [Notebook da execução / Run notebook](https://github.com/denisisikawa/orcamento-ia-databricks/blob/521203c7d936fc58c3d7924357b18d582c0b841b/Comentario-Executivo.ipynb)

## PT

**Execução observada:** 17/12/2026, 23h20 (Brasília), Databricks Free Edition. Dados sintéticos. Modo **Comentário CFO**, idioma **EN**, pacote **Software**, mês **07/2026**, cenário aplicado **`sem_evidencia`**, endpoint **`system.ai.gpt-oss-120b`**.

A nota de Microsoft 365 foi retirada da cópia em memória, sem alteração nos lançamentos. O realizado continuou **R$ 105,4 mil** e o orçamento **R$ 46 mil**. Do desvio de **R$ 59,4 mil**, **R$ 53,4 mil** tinham suporte: **R$ 45 mil** da implantação pontual do ERP e **R$ 8,4 mil** de novas licenças e reajuste no CRM. Os **R$ 6 mil** de Microsoft 365 ficaram sem causa comprovada. A composição exata do CRM vem dos dados de suporte; a saída original a resume como aumento de licenças.

**Tradução da resposta observada:** A despesa realizada de R$ 105,4 mil ficou R$ 59,4 mil acima do orçamento de R$ 46 mil. Há evidência para R$ 53,4 mil: R$ 8,4 mil de aumento no CRM e R$ 45 mil da implantação do ERP. R$ 6 mil permanecem sem causa comprovada. Mantenha os R$ 45 mil fora da base de custos recorrentes. Antes de ajustar o forecast, verifique a origem dos R$ 6 mil e confirme se haverá novos custos recorrentes. O lançamento de Microsoft 365 ainda precisa de evidência.

**O que o teste demonstra:** retirar uma fonte não muda a aritmética, mas reduz a parcela explicada. O modelo não atribuiu uma causa ao valor sem evidência, não repetiu a unidade monetária e não tratou uma despesa pontual como parte da base recorrente. A análise ainda exige revisão financeira e não aprova uma mudança no forecast.

## EN

**Observed run:** December 17, 2026, 11:20 p.m. Brasília time, Databricks Free Edition. Synthetic data. **CFO commentary** mode, **EN**, **Software**, **07/2026**, applied scenario **`sem_evidencia`**, endpoint **`system.ai.gpt-oss-120b`**.

The Microsoft 365 note was removed from the in-memory copy without changing ledger amounts. Actual spending remained **BRL 105.4k** against a **BRL 46k** budget. **BRL 53.4k** of the **BRL 59.4k** overrun was supported: **BRL 45k** for the one-time ERP rollout and **BRL 8.4k** for additional CRM licenses and a price increase. The cause of the remaining **BRL 6k** Microsoft 365 variance was not documented. The exact CRM split comes from the supporting data; the original output summarizes it as a license increase.

**Original model output (transcribed):**

> **July software spend BRL 105.4k vs budget BRL 46k: +BRL 59.4k**
>
> BRL 105.4k exceeds the budgeted BRL 46k by BRL 59.4k. BRL 53.4k is documented: BRL 8.4k from CRM license increase and BRL 45k from ERP implementation. An unexplained variance of BRL 6k remains without evidence. Exclude the BRL 45k from the recurring cost baseline. Verify the source of the BRL 6k before adjusting the forecast and confirm whether any new recurring items will arise. The pending Microsoft 365 expense requires evidence.

**What this test demonstrates:** removing a source leaves the arithmetic unchanged but reduces the supported amount. The model did not assign a cause to the unsupported amount, duplicate the currency unit, or treat a one-time expense as recurring. The result still needs financial review; it does not approve a forecast change.
