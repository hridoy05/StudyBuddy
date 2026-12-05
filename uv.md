# Python & uv Commands Cheat Sheet

All commands should be run from the `studybuddy/` root directory.

## 1. Project Setup

| Command | Why / What happens |
|---|---|
| `uv init` | Initializes a Python project and creates `pyproject.toml`. |
| `uv init --python 3.12` | Initializes a project using Python 3.12. |
| `uv python install 3.12` | Downloads Python 3.12. |
| `uv python pin 3.12` | Sets Python 3.12 as the project version. |
| `uv sync` | Creates `.venv` and installs dependencies. |

## 2. Package Management

| Command | Why / What happens |
|---|---|
| `uv add fastapi` | Installs FastAPI and adds it to `pyproject.toml`. |
| `uv add openai` | Installs OpenAI package. |
| `uv add python-dotenv` | Installs environment variable package. |
| `uv add --dev pytest` | Installs pytest for development. |
| `uv add --dev jupyter` | Installs Jupyter Notebook. |
| `uv remove fastapi` | Removes FastAPI. |
| `uv remove --dev pytest` | Removes pytest. |
| `uv tree` | Shows dependency tree. |
| `uv pip list` | Lists installed packages. |

## 3. Running Python

| Command | Why / What happens |
|---|---|
| `uv run python` | Opens Python interactive shell. |
| `uv run python main.py` | Runs main.py. |
| `uv run python script.py` | Runs a Python script. |
| `uv run python -m pytest` | Runs pytest. |
| `uv run python -c "print('Hello')"` | Executes a Python command directly. |

## 4. FastAPI

| Command | Why / What happens |
|---|---|
| `uv run fastapi dev main.py` | Starts FastAPI development server with auto-reload. |
| `uv run fastapi dev main.py --port 8000` | Starts server on port 8000. |
| `uv run fastapi run main.py` | Starts FastAPI production server. |

**URLs:**
- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 5. Jupyter

| Command | Why / What happens |
|---|---|
| `uv run jupyter notebook` | Opens Jupyter Notebook in browser. |
| `uv run jupyter lab` | Opens JupyterLab in browser. |

## 6. Testing

| Command | Why / What happens |
|---|---|
| `uv add --dev pytest httpx` | Installs testing packages. |
| `uv run pytest` | Runs all tests. |
| `uv run pytest -v` | Runs tests with detailed output. |
| `uv run pytest tests/` | Runs tests inside tests folder. |

## 7. Code Formatting (Ruff)

| Command | Why / What happens |
|---|---|
| `uv add --dev ruff` | Installs Ruff. |
| `uv run ruff check .` | Checks Python code. |
| `uv run ruff check . --fix` | Automatically fixes supported issues. |
| `uv run ruff format .` | Formats Python files. |

## 8. Virtual Environment (.venv)

| Command | Why / What happens |
|---|---|
| `uv sync` | Creates or updates `.venv`. |
| `source .venv/bin/activate` | Activates virtual environment manually. |
| `deactivate` | Deactivates virtual environment. |
| `uv run python -c "import sys; print(sys.executable)"` | Shows the Python interpreter path. |

**Note:** You don't need to activate `.venv` manually when using `uv run`.

## 9. Dependency Updates

| Command | Why / What happens |
|---|---|
| `uv lock` | Updates lockfile if needed. |
| `uv lock --upgrade` | Updates dependencies to newer allowed versions. |
| `uv lock --upgrade-package fastapi` | Updates FastAPI and its allowed dependencies. |
| `uv sync` | Installs versions recorded in uv.lock. |

## 10. Important Files

| File | Why it is used |
|---|---|
| `pyproject.toml` | Stores project settings and dependencies. |
| `uv.lock` | Stores exact dependency versions. |
| `.python-version` | Stores Python version. |
| `.venv/` | Contains local Python environment. |
| `.env` | Stores API keys and environment variables. |

**Important:** Commit `pyproject.toml`, `uv.lock`, and `.python-version`. Never commit `.venv/` or `.env`.

## Everyday Commands

```bash
# Install or sync dependencies
uv sync

# Add a package
uv add package-name

# Remove a package
uv remove package-name

# Run FastAPI
uv run fastapi dev main.py

# Run tests
uv run pytest

# Format Python code
uv run ruff format .

# Open JupyterLab
uv run jupyter lab
