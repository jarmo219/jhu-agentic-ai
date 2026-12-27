# Local setup on Windows

How I set up the environment for Sentinel Finance in VS Code. The notebook, tests and analyst reports come from the course and aren't included in this repo.

## 1. Create a Python 3.12 environment

I used 3.12 because the same pinned packages wouldn't install on Python 3.14 in an earlier project.

```powershell
py -3.12 -m venv .venv312
.\.venv312\Scripts\Activate.ps1
python --version    # Python 3.12.x
```

## 2. Install the packages

```powershell
python -m pip install -r requirements.txt
```

## 3. Add credentials

Create `config.json` next to the notebook:

```json
{
  "API_KEY": "your-openai-key",
  "OPENAI_API_BASE": "https://api.openai.com/v1",
  "TAVILY_API_KEY": "your-tavily-key"
}
```

Check that Git ignores it before you commit anything:

```powershell
git check-ignore -v config.json
```

## 4. Pick the right kernel

If several projects have an environment called `.venv312`, VS Code shows the same label for all of them. Run this in a cell to see which one you are really using:

```python
import sys, os
print(sys.executable)
print(os.getcwd())
```

## Problems I hit

| Problem | Fix |
|---|---|
| VS Code didn't list the new environment | Command Palette, **Python: Select Interpreter**, **Enter interpreter path** |
| The notebook used another project's packages | Checked `sys.executable`, then switched kernel |
| Server code changes had no effect | The MCP server is a separate process, so it has to be relaunched after every change |
| Port 8765 already in use | Stop the old server process before starting a new one |
