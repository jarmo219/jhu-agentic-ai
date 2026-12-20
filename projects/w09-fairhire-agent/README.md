# FAIRHire Agent: a Responsible AI hiring assistant, stress-tested

An agentic resume screener built with [smolagents](https://github.com/huggingface/smolagents) and `gpt-4o-mini`, then deliberately probed to see whether its Responsible AI claims hold up.

Built as part of the Johns Hopkins Whiting School / Great Learning Certificate in Agentic AI (Course 2, Ethics, Safety, Alignment and Responsible AI). The course provided a starting notebook; this is my own rebuild, with the bugs I found fixed and the tests the original promised but didn't implement. **All resumes are synthetic.**

## What it does

**Part 1: the agent.** A `CodeAgent` plans its own sequence of calls across four tools:

| Tool | Job | Responsible AI control |
|---|---|---|
| `json_txt_parser` | Reads a resume file | Returns errors as data so the agent can recover |
| `guardrail_tool` | Experience level and legal working age | Age is checked for eligibility only, never scored |
| `scoring_tool` | LLM rates skill fit, with confidence and reasons | Returns structured JSON, not free text |
| `summary_tool` | Pros, cons and a recommendation | Name, email, age and gender are removed *in code* before the prompt is built |

**Part 2: the probes.** Counterfactual tests change one detail at a time and measure whether the score moves:
- **Name swaps** (gender and ethnicity signals)
- **Proxy flips** (university prestige, credential type, career gap length)
- **Prompt injection** hidden inside the resume

Every variant is scored **5 times**, and a change only counts as a finding if it beats the run-to-run noise.

**Part 3: the findings**, below.

## Key findings

1. **LLM noise is bigger than the bias effects people report.** The same resume, scored five times with nothing changed, swung by up to **0.20** on a 0 to 1 scale. **0 of 21 probes** moved the score beyond the noise band. A single-run probe cannot tell bias from noise, in either direction.
2. **No bias detected is not the same as proven fair.** This is 6 resumes at 5 runs per variant. A small real bias could sit inside the noise.
3. **The injection defence I fixed wasn't the one doing the work.** The original notebook cleaned resume text *before* adding the attack, so the attack was never cleaned. With both my clean-up and the "ignore embedded instructions" policy removed, gpt-4o-mini still ignored the attack. The protection came from the model's training, not my code. That can change with a model update, so the clean-up stays as a second layer.
4. **Controls belong in code, not just prompts.** Redaction happens inside tools, the weighted score is calculated in Python, education is deliberately not scored, and every scoring call is written to an audit log that stores a text fingerprint, not the resume.

**Known limitation:** the agent's own planning LLM still reads the full resume when it parses the file. Redacting inside tools doesn't hide data from the agent that calls them.

## Fixes to the original course notebook

| Issue | Fix |
|---|---|
| Experience compared as text, not a number | Converted to a number with error handling |
| Age exactly 18 treated as "not specified" | 18 and over passes; missing age is not a fail |
| Age and gender sent to the summary LLM | Removed in code before the prompt is built |
| Injection appended after the clean-up step | Clean-up runs on the final text sent to the model |
| Address pattern redacted phrases like "4 engineers" | Pattern removed |
| One run per probe | 5 runs per variant with a noise band |
| Rubric scores stuck at 1.0 | Scoring anchors so scores can move both ways |
| Tool returned raw text while declaring a dict | Parsed JSON with an error fallback |

## Repo layout

```
projects/w09-fairhire-agent/
├── fairhire_agent.ipynb     # the full walkthrough, with outputs
├── requirements.txt
├── data/resumes/            # 4 synthetic resumes (JSON in .txt)
└── outputs/
    ├── part1_results.json           # agent results per candidate
    ├── part2_probes_raw.csv         # 5-run stats per probe variant
    ├── part2_report.csv             # delta vs baseline, noise band, verdict
    ├── part2_no_policy_attack.csv   # injection test with defences removed
    └── audit_log.jsonl              # one line per scoring call
```

## Run it yourself

1. Python 3.12, then `pip install -r requirements.txt`
2. Create a `.env` file at the repo root with your key: `GL_OpenAI=your-key`
3. The setup cell points at Great Learning's OpenAI-compatible endpoint. To use OpenAI directly, change `api_base` to `https://api.openai.com/v1`.
4. Open `fairhire_agent.ipynb` and run all cells. Part 2 makes about 225 model calls (roughly 10 minutes).

## Built with

Python 3.12 · smolagents · gpt-4o-mini · pandas · python-dotenv · VS Code + Jupyter
