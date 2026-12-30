# Banking Insights Agent — Text-to-SQL with LangGraph

A Python-based database insights agent that converts natural-language questions into SQL queries and generates answers using a LangGraph workflow.

## Overview

This project explores how AI agents can interact with relational databases to answer business-related questions.

Instead of writing SQL manually, users can ask questions in natural language. The agent interprets the request, generates SQL, executes the query, and presents the result.

## Features

- Natural-language to SQL query generation
- LangGraph-based agent workflow
- SQLite database integration
- Database schema awareness
- Query execution and result handling
- Domain-specific instructions through a database skill
- Configurable model and database settings

## Tech Stack

- Python
- LangChain
- LangGraph
- LangChain Community
- SQLAlchemy
- SQLite
- OpenAI API

## Project Structure

```text
text2sql-project5/
│
├── src/
│   ├── main.py
│   ├── agent_utils.py
│   └── skills/
│       └── operations-insights-db/
│           └── SKILL.md
│
├── .env.example
├── requirements.txt
├── setup.sh
└── README.md
```

## How It Works

1. The user submits a question in natural language.
2. The agent interprets the question and identifies the relevant database information.
3. The language model generates an SQL query.
4. The query is executed against the SQLite database.
5. The agent uses the query results to generate a natural-language response.

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/jaskirat3030/Banking-Insights-Agent.git
cd Banking-Insights-Agent/text2sql-project5
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Add your OpenAI API key to `.env`:

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4.1-mini
OPENAI_TEMPERATURE=0
DB_PATH=operations_insights.db
SKILLS_DIR=./skills
SKILL_NAME=operations-insights-db
```

Never upload your actual API key to GitHub.

### 5. Add the database

The SQLite database is not included in this repository.

Place the required `operations_insights.db` file in the location expected by your `DB_PATH` configuration.

### 6. Run the application

```bash
python src/main.py
```

## Configuration

| Variable | Description |
|---|---|
| `OPENAI_API_KEY` | OpenAI API key |
| `OPENAI_MODEL` | Language model |
| `OPENAI_TEMPERATURE` | Model temperature |
| `DB_PATH` | SQLite database path |
| `SKILLS_DIR` | Directory containing agent skills |
| `SKILL_NAME` | Skill used by the agent |

## Future Improvements

- Support for additional database systems
- Improved SQL validation and error handling
- More advanced analytical queries
- Interactive web interface
- Query history and logging
- Enhanced agent evaluation

## Learning and Attribution

This project is a local implementation and adaptation of a guided Text-to-SQL agent learning project. It is intended for educational purposes and further independent development.

## Author

**Jaskirat Singh**

B.Tech — Artificial Intelligence and Machine Learning

GitHub: [@jaskirat3030](https://github.com/jaskirat3030)