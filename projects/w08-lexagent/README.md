# LexAgent: a ReAct agent for rental law reasoning

**Johns Hopkins University × Great Learning, Certificate Program in Agentic AI, Week 8 (Planning and Reasoning Mechanisms)**

LexAgent is an AI agent that answers tenant and landlord questions about New York rental law. It checks whether a question is in scope, searches policy documents and past cases, goes to the web when its own documents fall short, and can rewrite lease clauses so they comply with the law. An evaluation layer then scores both *how* it worked and *whether the answer is backed by evidence*.

The lab notebook and its datasets were provided by the course, so they aren't published here. This folder documents how I set it up and ran it, what I tested, what I found, and what I learned.

> Demo scenario for learning purposes. Nothing here is legal advice.

![LexAgent infographic](images/infographic.png)

---

## Architecture

```mermaid
flowchart LR
    Q[User question] --> A[Agent node<br/>GPT-4o-mini<br/>ReAct prompt]
    A -- "Action + Action Input" --> T[Tools node]
    T -- "MCP call over<br/>streamable HTTP" --> S[(MCP server<br/>FastMCP)]
    S --> T1[parse_query<br/>scope guard]
    S --> T2[policy_search_tool<br/>RAG over policy PDF]
    S --> T3[cases_search_tool<br/>RAG over case PDF]
    S --> T4[tavily_web_search_tool<br/>live web search]
    S --> T5[rewrite_legal_clause<br/>LLM rewrite]
    T -- "Observation" --> A
    A -- "Final Answer" --> F[Answer]
    F --> E[Evaluation<br/>task checks + GPT-4o judge]
```

The agent loop is a **LangGraph state graph** with two nodes. The agent node reasons and picks a tool. The tools node calls that tool on a separate **MCP server** process and returns the real result as an Observation. The loop repeats until the agent gives a final answer or hits an 8-step cap.

---

## Skills demonstrated

| Skill | What it involved | Technology |
|---|---|---|
| **ReAct reasoning** | Thought, Action, Observation loop with a step cap and recovery from malformed model output | LangGraph, LangChain |
| **Tool serving with MCP** | Five tools exposed by a standalone server; every tool call is a real client-to-server round trip | MCP, FastMCP, `langchain-mcp-adapters`, streamable HTTP |
| **Retrieval-augmented generation** | PDFs split into overlapping chunks, embedded and searched by meaning | Chroma, OpenAI `text-embedding-3-small`, pypdf |
| **Guardrails** | Scope check before any search; a stop sequence on `Observation:` so the model can't write its own evidence | Rule-based validation, stop tokens |
| **Agent evaluation** | Six deterministic task-completion checks, plus an LLM judge scoring groundedness, faithfulness, relevance and citation precision | GPT-4o as judge |
| **Environment engineering** | Moved a Colab notebook to a local Windows setup, resolved version conflicts, kept secrets out of a public repo | Python 3.12, venv, VS Code, Jupyter, Git |

---

## Test runs

| # | Scenario | Tools used | Result |
|---|---|---|---|
| 1 | Landlord demands a 12-month security deposit | `parse_query`, `policy_search_tool` | Correct: illegal under NY's one-month cap |
| 2 | Landlord wants a fast eviction and to change the locks | `parse_query`, `policy_search_tool`, `cases_search_tool` | Correct: court process required; self-help eviction is illegal |
| 3 | Rewrite a seven-clause draft lease to comply with NY law | `parse_query`, `policy_search_tool`, `cases_search_tool`, `rewrite_legal_clause` | Correct: clauses rewritten with explanations |
| 4 | Employment-law question (designed to fail) | `parse_query` | Refused as out of scope; no search run |
| 5 | NY's 2024 Good Cause Eviction Law (not in local documents) | `parse_query`, `policy_search_tool`, `cases_search_tool`, `tavily_web_search_tool` | **Ungrounded**: see below |

### The most useful finding

In run 5 the agent behaved exactly as designed. It noticed its local documents didn't cover a 2024 law and searched the web. The web search returned an off-topic page about an apartment building in Los Angeles and a judge's biography. The agent then wrote a confident, detailed answer that none of the retrieved evidence supported.

Every process check would pass on a run like this. The tools were called in the right order, and nothing errored. The answer was still not grounded.

**Lesson: task complete is not the same as correct.** Process metrics and evidence-based judging measure different things, and an agent needs both.

---

## What I would improve next

1. **Check that search results are relevant before using them.** Filter or re-rank web results against the question, and have the agent say "I couldn't find reliable sources" rather than answer from its training data.
2. **Make the scope guard sturdier.** `parse_query` matches keywords as substrings, so `"rent"` also matches words like *current* and *parent*. An off-topic question could slip through. Matching whole words, or a small classifier, would be more reliable.
3. **Track evaluation scores over time.** Keep a fixed set of test questions with expected tool paths, and fail the build if groundedness drops.
4. **Support more than one jurisdiction.** Add document sets per state or country, each as its own MCP server.

---

## Running it locally

I ran the lab in VS Code on Windows instead of Google Colab. See [SETUP.md](SETUP.md) for the full steps. The main points:

- The pinned packages (for example `pydantic<2.12` and `langchain 0.3`) don't install on Python 3.14, so the lab gets its **own Python 3.12 virtual environment**.
- API keys live in a `config.json` that is **gitignored**. They are never committed.
- The MCP server runs as a background process on `127.0.0.1:8765`, started and stopped from the notebook.

Package versions are in [requirements.txt](requirements.txt).

---

## Stack

LangGraph · LangChain · Model Context Protocol (FastMCP) · Chroma · OpenAI GPT-4o-mini and GPT-4o · OpenAI embeddings · Tavily · Python 3.12 · Jupyter · VS Code
