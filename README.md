# Agentic AI portfolio

**Jarmo Crivelli · Johns Hopkins University × Great Learning, Certificate Program in Agentic AI (October 2026 to March 2027)**

I work in strategic partnerships and go-to-market, most recently helping generative AI partners go to market at AWS. I started my career as a software developer. This repo is where I build the systems I talk about: each project is set up and run end to end, then tested until something breaks.

---

## Projects

| Week | Project | What it does | What I found | Key tech |
|:---:|---|---|---|---|
| 5 | [**DualLens Analytics**](projects/w05-duallens-analytics) | Ranks five tech companies by combining financial data with RAG over their AI-strategy documents. An LLM judge scores the answers. | A perfect 5/5 from the judge isn't proof when the same model answers and judges | RAG, ChromaDB, LLM-as-a-judge |
| 8 | [**LexAgent**](projects/w08-lexagent) | A ReAct agent that answers New York rental-law questions, with its tools served over MCP and an evaluation layer on top | The agent passed every process check and still gave an ungrounded answer | LangGraph, MCP, RAG, GPT-4o judge |
| 9 | [**FAIRHire**](projects/w09-fairhire-agent) | A resume-screening agent with guardrails and privacy controls, stress-tested with bias probes and prompt injection | LLM noise (up to 0.20) was bigger than every bias effect I tested for | smolagents, counterfactual testing, red teaming |
| 10 | [**Sentinel Finance**](projects/w10-sentinel-finance) | An investment-research agent with two-layer guardrails on both input and output, and an audit log | It passed every check with a wrong answer. Changing the prompt didn't fix it; changing the code did | LangGraph, MCP, RAG, guardrails |
| Side project | [**Answer auditor pilot**](projects/answer-auditor-pilot) | Tests how often AI assistants give wrong answers from a company's own documents, to decide whether a checking tool is worth building | A better prompt fixed two of three error types. The third needs a few lines of code, not another AI | Evaluation design, Gemini, GPT-OSS, automated marking |

<table>
  <tr>
    <td align="center" width="25%"><a href="projects/w05-duallens-analytics"><img src="projects/w05-duallens-analytics/images/financial_metrics.png" alt="DualLens financial metrics by company"></a><br><b>DualLens</b></td>
    <td align="center" width="25%"><a href="projects/w08-lexagent"><img src="projects/w08-lexagent/images/infographic.png" alt="LexAgent infographic"></a><br><b>LexAgent</b></td>
    <td align="center" width="25%"><a href="projects/w09-fairhire-agent"><img src="projects/w09-fairhire-agent/images/infographic.png" alt="FAIRHire infographic"></a><br><b>FAIRHire</b></td>
    <td align="center" width="25%"><a href="projects/w10-sentinel-finance"><img src="projects/w10-sentinel-finance/images/infographic.png" alt="Sentinel Finance infographic"></a><br><b>Sentinel Finance</b></td>
  </tr>
  <tr>
    <td align="center" width="25%"><a href="projects/answer-auditor-pilot"><img src="projects/answer-auditor-pilot/images/infographic.png" alt="Answer auditor pilot infographic"></a><br><b>Answer auditor pilot</b></td>
  </tr>
</table>

---

## The thread running through them

Every project ended the same way: the obvious success signal was misleading.

- **DualLens:** every answer scored 5/5 for groundedness. The same model wrote and judged them, so the score couldn't tell good answers from bad ones.
- **LexAgent:** every tool was called in the right order and nothing errored. The answer was still unsupported by its evidence. *Task complete is not the same as correct.*
- **FAIRHire:** the course demo reported name-swap bias from single runs. Scored five times, the same resume swung by more than any of those effects. *You can't claim bias, or fairness, from one LLM run.*
- **Sentinel Finance:** the test passed, the safety judge said SAFE, and the sources were cited. The answer still claimed a report was missing when it was in the database. *A prompt is a request. Code is a control.*
- **Answer auditor pilot:** my marking code passed an answer whose final line was right and whose written answer was wrong. *Check what the user sees, not only what the code can parse.*

That's the lens I'm taking into Course 3, which covers evaluation, observability and security of agentic systems.

---

## Skills across the portfolio

| Skill | DualLens | LexAgent | FAIRHire | Sentinel | Auditor pilot |
|---|:---:|:---:|:---:|:---:|:---:|
| Retrieval-augmented generation | ✓ | ✓ | | ✓ | |
| LLM-as-a-judge evaluation | ✓ | ✓ | | ✓ | |
| Agent architectures (ReAct, code-writing agents) | | ✓ | ✓ | ✓ | |
| Tool serving with MCP | | ✓ | | ✓ | |
| Guardrails | | ✓ | ✓ | ✓ | |
| Statistical evaluation of LLM output | | | ✓ | | |
| Bias testing and prompt-injection red teaming | | | ✓ | ✓ | |
| Privacy by design | | | ✓ | | |
| Data analysis and visualisation | ✓ | | ✓ | | |
| Environment engineering: local setup, secrets kept out of Git | | ✓ | ✓ | ✓ | ✓ |
| Evaluation design: baselines, controls and stop rules | | | ✓ | | ✓ |

---

## Coming next

Next up: Course 3 on multi-agent systems, evaluation, observability and security.

---

## How this repo is organised

- One folder per project in `projects/`, named by week for course projects. Each has a README with its architecture, skills, results and what I'd change.
- API keys live in a gitignored file and are never committed.
- Course materials (lab notebooks, datasets, PDFs) are licensed for personal use, so they aren't published. Where a notebook is here, it's my own submission or rebuild, and any data is synthetic or public.

**Stack across projects:** Python · OpenAI (gpt-4o-mini, gpt-4o, embeddings) · LangGraph · LangChain · smolagents · MCP (FastMCP) · ChromaDB · pandas · matplotlib · Jupyter · VS Code · Git
