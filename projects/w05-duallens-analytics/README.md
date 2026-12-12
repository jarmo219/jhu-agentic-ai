# DualLens Analytics: AI-powered investment research

**Johns Hopkins University Certificate Program in Agentic AI, Project 1 (Generative AI Foundations). Graded submission.**

DualLens Analytics ranks five technology companies as investment candidates by looking at each one through two lenses:

- **The numbers**: three years of share prices and key financial metrics from Yahoo Finance.
- **The narrative**: each company's AI strategy, read from its AI-initiative documents with a retrieval-augmented generation (RAG) pipeline.

An LLM combines both into a ranked recommendation, and a second LLM call acts as a judge, scoring the RAG answers for groundedness and relevance.

> Built for learning. The output is not investment advice.

**Notebook:** [DualLens_Analytics.ipynb](DualLens_Analytics.ipynb), my graded submission with all outputs. The cells that displayed my API key were removed before publishing.

---

## Architecture

```mermaid
flowchart LR
    subgraph Numbers["Financial lens"]
        Y[yfinance<br/>3 years of prices<br/>+ financial statements] --> M[Metrics table<br/>pandas]
        M --> C[Charts<br/>matplotlib]
    end
    subgraph Narrative["Narrative lens"]
        P[5 company PDFs<br/>pdfplumber] --> K[Chunks<br/>500 chars, 50 overlap]
        K --> V[(ChromaDB<br/>OpenAI embeddings)]
        V --> R[RAG Q&A<br/>gpt-4o-mini]
        R --> J[LLM judge<br/>groundedness + relevance]
    end
    M --> L[Ranking LLM<br/>gpt-4o-mini]
    R --> L
    L --> O[Ranked recommendation<br/>with evidence]
```

---

## What it produced

### Financial lens

![Closing prices over three years](images/closing_prices.png)

| Company | Revenue growth | Profit margin | Return on equity |
|---|---:|---:|---:|
| Amazon | 12.4% | 10.8% | 22.3% |
| Google | 15.1% | 32.8% | 35.7% |
| IBM | 7.6% | 15.7% | 35.2% |
| Microsoft | 14.9% | 39.0% | 34.4% |
| NVIDIA | 65.5% | 55.6% | 101.5% |

![Financial metrics by company](images/financial_metrics.png)

*Data pulled from Yahoo Finance in April 2026.*

### Narrative lens

- Five AI-initiative PDFs (about 11,500 words in total) split into **199 chunks** and embedded into ChromaDB.
- Five RAG test questions, one per company. Every retrieval came back from the right company's document.
- The LLM judge scored all five answers **5/5 for groundedness and 5/5 for relevance**. See the caveat below.

### Ranking

| Rank | Company | Main reasoning (from the model) |
|---|---|---|
| 1 | NVIDIA | Strongest on every financial metric, plus AI-driven products |
| 2 | Google | Solid growth and margins; Vertex AI and Project Astra |
| 3 | Microsoft | Highest margin after NVIDIA; Microsoft 365 Copilot |
| 4 | Amazon | Lower margin; SageMaker as the AI strength |
| 5 | IBM | Lowest revenue growth, despite strong enterprise AI with Granite |

---

## Skills demonstrated

| Skill | What it involved | Technology |
|---|---|---|
| **Financial data handling** | Pulled prices and statements, calculated metrics, handled missing data | yfinance, pandas |
| **Data visualisation** | Trend chart and per-metric comparison charts | matplotlib |
| **Document ingestion** | Extracted PDF text and split it into overlapping chunks | pdfplumber |
| **Vector search** | Embedded chunks and searched them by meaning | ChromaDB, OpenAI embeddings |
| **RAG** | Grounded Q&A with a strict "only use the context" system prompt | OpenAI API, gpt-4o-mini |
| **LLM-as-a-Judge** | Rubric-based scoring returned as JSON | gpt-4o-mini |
| **Multi-source fusion** | Combined structured metrics and unstructured insights in one ranking prompt | Prompt engineering |
| **Defensive coding** | Every step checks its inputs, catches errors and says how to fix them | Python |

---

## Looking back: what I'd change

Re-reading the outputs after the course moved on to evaluation:

1. **A perfect score from the judge isn't proof.** All ten scores were 5/5, and the same model (gpt-4o-mini) both answered and judged. A stricter judge, a different judge model, or a few deliberately unanswerable questions would show whether it can tell good answers from bad ones.
2. **The questions shape the narrative lens.** The NVIDIA question asked about DLSS 4, a gaming feature, so the ranking cites gaming as NVIDIA's AI strength rather than its data-centre business. A fixed set of strategy questions per company would make the comparison fairer.
3. **The financial lens dominates.** The final order tracks the metrics closely. Scoring the AI-initiative side on an explicit rubric would give it real weight in the ranking.
4. **Smarter chunking.** Fixed 500-character chunks can split sentences. Splitting on paragraphs or tokens would keep the meaning intact.
5. **Evaluate more than five questions.** A gold set with known answers would give a measurable baseline to improve against.

---

## Running it

The notebook was built in Google Colab.

1. Install the packages: `pip install -r requirements.txt`
2. Create `config.json` next to the notebook (and keep it out of Git):
   ```json
   { "OPENAI_API_KEY": "your-key", "OPENAI_API_BASE": "https://api.openai.com/v1" }
   ```
3. Add the five company PDFs (`AMZN.pdf`, `GOOGL.pdf`, `IBM.pdf`, `MSFT.pdf`, `NVDA.pdf`). These were course materials and aren't included here.
4. In the cell that creates the OpenAI client, point `base_url` at your own endpoint.

---

## Stack

Python · OpenAI API (gpt-4o-mini, text-embedding-ada-002) · ChromaDB · pdfplumber · yfinance · pandas · matplotlib · Google Colab
