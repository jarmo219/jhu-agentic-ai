# Setup: running FAIRHire locally on Windows

The course delivered this lab as a Google Colab notebook. These are the steps I used to run my rebuild in VS Code on Windows.

## 1. Python environment

Use Python 3.12 in its own virtual environment. From the repo root in PowerShell:

```powershell
py -3.12 -m venv .venv312
.\.venv312\Scripts\Activate.ps1
pip install -r projects/w09-fairhire-agent/requirements.txt
```

The original Colab install also pulled in `langchain` and `langchain-community`. The notebook imported one loader from them but never used it, and LangChain 0.3 doesn't support Python 3.14, so I removed both.

## 2. API key

Create a file called `.env` at the **repo root** with one line:

```
GL_OpenAI=your-key-here
```

Check it is gitignored before adding the key:

```powershell
git check-ignore -v .env
```

This should print the `.gitignore` rule that covers it. The notebook loads the key with `python-dotenv`, which searches upward from the notebook's folder, so it finds the root `.env`.

I typed the key into VS Code, not the terminal, because PowerShell saves commands to a plain-text history file.

## 3. Endpoint

The setup cell points at Great Learning's OpenAI-compatible endpoint. To use your own OpenAI key instead, change `api_base` to `https://api.openai.com/v1`.

## 4. Kernel

Open `fairhire_agent.ipynb`, click **Select Kernel**, and choose the `.venv312` interpreter. The first code cell prints the Python path so you can confirm it.

## 5. Run

Run all cells. Part 1 takes about 3 minutes, and Part 2 makes about 225 model calls (roughly 10 minutes). Results are written to `outputs/`.

## Notes

- `CodeAgent` runs the agent's code in a restricted sandbox. If the model names a variable the same as a built-in tool (it tried `exp`), the step fails and the agent retries. I raised the step cap from 8 to 12 to leave room for that.
- Scores vary between runs, which is the point of Part 2. Your numbers will differ slightly from mine.
