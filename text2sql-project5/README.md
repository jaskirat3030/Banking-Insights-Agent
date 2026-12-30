# Text2SQL Database Insights Agent (LangGraph) - local version

This is a local Python version of the Google Colab notebook
`src/updated_Week_3_Session_2_Project_5_Building_a_Database_Insights_Text2SQL_Agentic_AI_System_with_LangGraph.ipynb`.
It builds a LangGraph agent that answers plain-English questions about the SQLite database
`src/operations_insights.db` by writing and running SQL, then grades its answers on 3 test questions
with an LLM judge. It is a command-line script, not a web app, so there is no port or host.

## What is in this folder

| Path | What it is |
|---|---|
| `src/main.py` | All notebook code cells, in order, converted to a script |
| `src/agent_utils.py` | Helper the notebook downloaded (pretty-prints agent steps) |
| `src/operations_insights.db` | The SQLite database the notebook downloaded |
| `src/skills/`, `src/skills.zip` | Database description ("skill") the agent uses as context |
| `src/updated_..._Project_5_....ipynb` | Copy of the original notebook (the hardcoded API key was removed from this copy) |
| `requirements.txt` | Python packages with pinned versions |
| `.env.example` | Template of settings; copied to `.env` |
| `openai_key.txt` | Separate file holding the OpenAI key (placeholder for now) |
| `setup.sh` | Optional one-step setup (venv + install + create .env) |
| `run_output.txt` | Terminal output of the test run |

## Run it step by step

1. Go into the project folder (use the path where you saved it):

```
cd /workspace/shared/text2sql-project5
```

2. Create a virtual environment:

```
python3 -m venv venv
```

3. Activate it (macOS/Linux; on Windows use `venv\Scripts\activate`):

```
source venv/bin/activate
```

4. Install the dependencies:

```
pip install -r requirements.txt
```

5. Create your settings file from the template:

```
cp .env.example .env
```

6. Put your real OpenAI API key in. Open `.env` and replace the placeholder on the `OPENAI_API_KEY=` line with your real key. Also open `openai_key.txt` and replace the placeholder line `sk-test-XXXX-replace-with-real-key` with your real key. The key in `.env` is used first; `openai_key.txt` is only used if `.env` has no key. Never share these files or commit them.

7. Start the app:

```
python src/main.py
```

Optional shortcut instead of steps 2 to 5:

```
bash setup.sh
```

## Expected output

The script prints, in notebook order: the SQLite version and table list, sample rows from each table,
the tool list, the skill list, then the agent's answers to the demo questions
("Why did Finance miss SLA in Q1?", "Which department has the highest unresolved issues",
"What open issues exist in procurement?", "Top 3 departments with the most audits?",
"audit issues in Legal in 2024?"), and finally the evaluation suite:

```
STARTING EVALUATION SUITE - 3 Test Cases
...
EVALUATION COMPLETE
```

followed by a results table. A full run makes many OpenAI calls and takes a few minutes.
See `run_output.txt` for what the test run with the placeholder key produced.

## Settings (environment variables)

All settings are read from `.env` (or from real environment variables, which take priority).

| Variable | Default | Purpose |
|---|---|---|
| `OPENAI_API_KEY` | `sk-test-XXXX-replace-with-real-key` (placeholder) | Your OpenAI API key. Required. |
| `OPENAI_MODEL` | `gpt-4.1-mini` | Chat model for the SQL checker and the agent (notebook value). |
| `OPENAI_TEMPERATURE` | `0` | Model temperature (notebook value). |
| `DB_PATH` | `operations_insights.db` | SQLite database file, relative to `src/` or absolute. |
| `SKILLS_DIR` | `./skills` | Folder with the database skill files, relative to `src/`. |
| `SKILL_NAME` | `operations-insights-db` | Skill sub-folder describing this database. |

Not used by this project, so not added: max tokens, API base URL, polling interval, log level, port and host.
The notebook never sets them and it is not a server.

## Common errors and fixes

| Error | Fix |
|---|---|
| `openai.AuthenticationError: ... 401 ... Incorrect API key provided` | The key is missing, wrong, or still the `sk-test-` placeholder. Put your real key in `.env`. |
| `OPENAI_API_KEY is not set.` | Run `cp .env.example .env` and add your key. |
| `ModuleNotFoundError: No module named 'langchain...'` | Activate the venv (`source venv/bin/activate`) and run `pip install -r requirements.txt`. |
| `FileNotFoundError: Database not found: ...` | Check `DB_PATH`; the file `src/operations_insights.db` must exist. |
| `FileNotFoundError: Skill not found: ...` | Check `SKILLS_DIR` and `SKILL_NAME`; `src/skills/operations-insights-db/SKILL.md` must exist. |
| `RateLimitError` or quota errors from OpenAI | Your OpenAI account has no credit or hit a limit; check billing on platform.openai.com. |
| `python3: command not found` or venv errors | Install Python 3.10 or newer (the test used 3.13). |
