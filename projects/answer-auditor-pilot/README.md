# Answer auditor pilot: testing a product idea before building it

**Side project alongside the Johns Hopkins University × Great Learning Certificate Program in Agentic AI, December 2026**

Many companies now use AI assistants to answer questions from their own documents, such as policies, contracts and reports. The answers can sound right, quote real facts and still be wrong.

Two of my earlier agents did this: they passed every check and still gave answers I couldn't trust. That looked like a product: an "answer auditor" that reads an assistant's answer, compares it with the documents and catches what the usual checks miss. Before building it, I ran a pilot to see whether the errors were common enough to need one.

**An example from the pilot**

| | |
|---|---|
| **Question** | Did our six clinics meet the 75% patient satisfaction target overall? |
| **Document** | Lists each clinic's number of responses and satisfaction score |
| **AI answer** | "It is not possible to determine" |
| **Right answer** | No. 730 of 1,000 patients were satisfied, which is 73% |

**A better prompt fixed most of them, so I'm not building the general auditor.** One problem survived the prompt, and it needs a few lines of code rather than another AI.

I used Claude for the research, the test questions, the code and the reading of answers. I brought the idea from my own projects and ran both rounds. All documents, companies and figures in the questions are fictional.

<p align="center">
  <img src="images/infographic.png" alt="Answer auditor pilot infographic: an example of a wrong AI answer, how the test worked, the three errors found and whether stricter instructions fixed each one." width="560">
</p>

---

## Architecture

```mermaid
flowchart LR
    Q["10 questions<br/>+ fictional sources"] --> P1["Plain prompt"]
    Q --> P2["Strict prompt"]
    P1 --> M["2 models<br/>3 runs each"]
    P2 --> M
    M --> A[("120 answers<br/>saved as they arrive")]
    A --> C["Code marks the<br/>final line of figures"]
    A --> H["A reader checks<br/>the written answer"]
    C --> D{"Rule met?"}
    H --> D
    D -- "No" --> S["Don't build it"]
    D -- "Yes" --> B["Build it"]
```

I ran this twice. Round one used sources of a line or two. Round two buried the facts in one to two pages of similar text, and in two questions the search missed a document that was listed in the library.

### Design decisions

| Decision | Why |
|---|---|
| Decision rule written before running | It's easy to see what you hoped for in the results. Continue only if the strict prompt still failed on 3 of 10 questions, in more than one model |
| A strict prompt as the baseline | If one extra instruction fixes the problem, nobody needs a tool |
| 3 runs per question | FAIRHire showed me that one LLM run proves little |
| Models from two different makers | An error in one model might only be that model's habit |
| Code marks round two | An AI judging an AI was the weakness I was trying to avoid |
| Real gaps and ties included as controls | A checker that raises false alarms gets switched off |

The strict prompt adds three instructions: use only the sources, check every source before saying something is missing, and check that the conclusion matches the figures.

---

## Results

**Round one, short sources: 120 answers, no errors.** The questions were too easy to settle anything.

**Round two, long sources: 120 answers, three kinds of error.**

| Error | What happened | Plain prompt | Strict prompt |
|---|---|:---:|:---:|
| **False gap** | Gemini said the overall satisfaction rate couldn't be worked out. It could: 730 of 1,000 patients, or 73% | 3 of 3 runs | 0 of 3 |
| **Contradiction** | Gemini ranked a supplier with a 1.24% failure rate last, behind one with 1.6% | 2 of 3 runs | 0 of 3 |
| **Missed document** | No model warned that a listed document hadn't come back from the search. Most just said the sources didn't have the figure | 12 of 12 | 12 of 12 |

The first two rows are Gemini only. GPT-OSS made neither mistake. The third row covers both models and two questions.

The rule wasn't met, so the general auditor stops here.

### The most useful finding

The contradiction got past my marking code. Each answer ended with a line of figures for code to check, and that line was right. The written answer above it, the part a person would read, was wrong. It only showed up when the answers were read.

**Lesson: check what the user sees, not only what the code can parse.**

### The finding that changed my mind

After Sentinel Finance I wrote that "a prompt is a request, code is a control". Here a prompt was enough for two of the three errors. The third was different: the model couldn't fix a search it didn't run, and it didn't tell the user about the gap.

**Lesson: use a prompt for how the model reasons. Use code for what the model never saw.**

---

## Code: the missed-document check

**[missed_documents.py](code/missed_documents.py)** compares the documents a question names with the ones the search returned, and writes a warning for the user. It uses no model and no API key.

```text
Not checked: Dunlore Sustainability Report. The search didn't return anything
from this source, so the answer can't say what it contains.
```

On the ten round-two questions it flags the two with a missed document and none of the other eight. It was written after seeing those questions, so that shows it works as intended, not how it would do on new ones.

| File | Contents |
|---|---|
| [round1_short_sources.ipynb](notebooks/round1_short_sources.ipynb) | Round one: questions, prompts and collection |
| [round2_long_sources.ipynb](notebooks/round2_long_sources.ipynb) | Round two: harder questions and automatic marking |
| [round1_answers.csv](results/round1_answers.csv) | All 120 round-one answers with marks |
| [round2_answers.csv](results/round2_answers.csv) | All 120 round-two answers, with the code's mark and the mark after reading |
| [missed_documents.py](code/missed_documents.py) | The check, standard library only |
| [test_missed_documents.py](code/test_missed_documents.py) | 6 unit tests |

---

## Skills demonstrated

| Skill | What it involved | Technology |
|---|---|---|
| **Product validation** | Compared existing tools, set a stop rule, and followed it | Market scan, decision rules |
| **Evaluation design** | Questions with known answers, controls, a baseline to beat and repeated runs | Python, JSON |
| **Automated marking** | Checked each conclusion against the answer's own figures, allowing for rounding | Python `re`, pandas |
| **Failure analysis** | Had passing answers read again, which found an error the code missed | AI-assisted review |
| **Working across model providers** | Two services behind one client, with pacing, retries and resume for free limits | OpenAI SDK, Gemini API, Groq |
| **Retrieval checks** | Turned the one error the prompt didn't fix into a small, tested function | Python `unittest` |
| **Secrets handling** | Keys kept in a gitignored `.env` file | python-dotenv |

---

## What still isn't right

- **An AI did the reading.** Claude proposed the round-one marks, judged the missed-document answers and found the contradiction. For the round-two answers that passed, it read the final part of each one, not every word.
- **Only two of ten questions tested a missed document.** That problem could never have met a three-question rule by itself. I kept the rule as written and report it as a separate finding.
- **The prompts never asked models to look for unread documents.** "Not in the sources" can also be read as literally true. The finding is that the user isn't warned.
- **I didn't test the largest models.** Gemini 3.5 Flash-Lite is a small, low-cost model, and the GPT-OSS models are 20B and 120B open models. A leading model might avoid the first two errors even with the plain prompt. It might also notice the missed document, because the list of documents was in front of it.
- **The documents were easy.** They were short, tidy and made up for the test. Real company documents have scans, tables and versions that disagree, so the pilot may understate these errors.
- **It's a small test.** Ten questions a round can show that an error happens, not how often.
- **The rounds aren't a like-for-like comparison.** I moved to a larger GPT-OSS model in round two because of daily limits.

---

## What comes next: round three

The general auditor stops here. The missed-document check is still open, because this pilot couldn't answer the question that matters most: **how often does a real search miss a document the user needs?** I staged both misses myself.

| Round two | Round three |
|---|---|
| Made-up documents, one to two tidy pages | Real public documents, such as annual reports and council policies, with tables, long sections and older versions |
| Misses staged by hand | A real search over the documents, counting how often it misses one |
| Smaller models | A leading model as well |
| Prompts didn't mention unread documents | A prompt that asks the model to compare the document list with the search results |
| Final line marked by code, the rest read by an AI | Code checks the final line and the written answer, and an AI that didn't write the answers reads what code can't judge |

**The rule, set in advance:** build the check into a usable tool only if a real search misses a needed document in at least 1 in 10 questions, and the leading model, with the better prompt, still fails to warn the user in at least half of those cases.

If it passes, the tool would sit between the search and the model. It would compare the documents a question needs with the ones the search returned, then fetch what's missing or warn the user.

---

## Running it yourself

You need free API keys for [Gemini](https://aistudio.google.com) and [Groq](https://console.groq.com/keys).

1. `python -m pip install -r requirements.txt`
2. Add `GEMINI_API_KEY=` and `GROQ_API_KEY=` lines to a `.env` file at the repo root, with your keys after the equals signs. Check it's ignored: `git check-ignore -v .env`
3. Open a notebook and choose **Run All**. Round two took about 20 minutes.

The missed-document check needs no keys. From the `code` folder, run `python -m unittest -v`.

---

## Stack

Python 3.14 · OpenAI SDK · Gemini 3.5 Flash-Lite · GPT-OSS 20B and 120B on Groq · pandas · python-dotenv · Jupyter · VS Code
