# Northwind, chapter 2 of 6: do people use it?

Northwind Group (fictional bank and insurer) runs eight AI use cases. Six tools look at the same eight, each using
what the others produced, as of 2026-11-30. Synthetic data.

- **Takes:** the usage log and the gateway's bill.
- **Finds:** Contact-centre voice coaching is the most used of the eight: 92% of the people it is for.
- **Gives:** a recommendation per use case, to the board page.

Try it in the browser: [Do people use it?](https://flam7791.github.io/ai-adoption-tracker/)

| Chapter | Question | Repository |
|---|---|---|
| 1 | What do the models cost, and what leaves the building? | [governed-llm-gateway](https://github.com/flam7791/governed-llm-gateway) |
| 2 | Do people use it? | this one |
| 3 | Is it worth it? | [ai-value-realisation](https://github.com/flam7791/ai-value-realisation) |
| 4 | Is it allowed? | [ai-act-readiness](https://github.com/flam7791/ai-act-readiness) |
| 5 | Is it under control? | [bank-agent-control-tower](https://github.com/flam7791/bank-agent-control-tower) |
| 6 | Do our own rules work? | [policy-controls-lifecycle](https://github.com/flam7791/policy-controls-lifecycle) |

The board reads all six on [one page](https://flam7791.github.io/governed-ai-platform/). These files are
written by [run_case.py](https://github.com/flam7791/governed-ai-platform/blob/main/northwind/run_case.py), and
its CI fails if two tools contradict each other. Do not edit them by hand.
