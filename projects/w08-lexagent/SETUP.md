# Running LexAgent locally on Windows

How I moved the course's Colab notebook to VS Code on Windows. The notebook and datasets come from the course and aren't included in this repo.

## 1. Use Python 3.12

The pinned packages don't support Python 3.14. Install 3.12 alongside it:

```powershell
winget install --id Python.Python.3.12 -e
py -0    # should now list 3.12
```

## 2. Create a separate virtual environment

From the folder that holds the notebook:

```powershell
py -3.12 -m venv .venv312
.\.venv312\Scripts\Activate.ps1
python --version    # Python 3.12.x
```

## 3. Install the packages

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Skip the notebook's own `%pip install` cell, because its backslash line breaks don't work on Windows.

## 4. Add credentials

Create `config.json` next to the notebook:

```json
{
  "API_KEY": "your-openai-key",
  "OPENAI_API_BASE": "https://api.openai.com/v1",
  "TAVILY_API_KEY": "your-tavily-key"
}
```

Make sure it's gitignored before you commit anything:

```powershell
git check-ignore -v config.json
```

## 5. Run in VS Code

1. Open the folder in VS Code with `code .`
2. Open the notebook and choose the `.venv312` kernel.
3. Run the cells in order. The MCP server starts on `127.0.0.1:8765`. If Windows asks about network access for Python, allow it.
4. Run the cleanup cell at the end to stop the server.

## Known issues

- **The workflow diagram cell may time out.** It uses the external mermaid.ink service. This is harmless and doesn't affect the agent.
- **Port 8765 already in use.** Restart the kernel and run from the top.
