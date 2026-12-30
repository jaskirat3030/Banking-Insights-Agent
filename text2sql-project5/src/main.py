"""
Banking Insights Agent
A LangGraph-based Text-to-SQL agent for querying banking operations data.

Run from the project root:
    python src/main.py
"""

import os
import sys
import sqlite3
from pathlib import Path
from typing import Annotated, Literal
import pandas as pd

from typing_extensions import TypedDict

from langchain_community.utilities import SQLDatabase
from langchain_community.tools.sql_database.tool import (
    ListSQLDatabaseTool,
    InfoSQLDatabaseTool,
    QuerySQLCheckerTool,
    QuerySQLDatabaseTool,
)
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langgraph.graph import StateGraph, START, END

from agent_utils import format_message


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

SRC_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SRC_DIR.parent

os.chdir(SRC_DIR)

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))


def load_env_file(path: Path) -> None:
    """Load environment variables from a .env file."""
    if not path.exists():
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()

        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        os.environ.setdefault(
            key.strip(),
            value.strip().strip('"').strip("'")
        )


def load_key_file(path: Path):
    """Load an API key from an optional key file."""
    if not path.exists():
        return None

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()

        if line and not line.startswith("#"):
            if line.startswith("OPENAI_API_KEY="):
                return line.split("=", 1)[1].strip()

            return line

    return None


load_env_file(PROJECT_ROOT / ".env")

if not os.environ.get("OPENAI_API_KEY"):
    api_key = load_key_file(PROJECT_ROOT / "openai_key.txt")

    if api_key:
        os.environ["OPENAI_API_KEY"] = api_key

if not os.environ.get("OPENAI_API_KEY"):
    raise EnvironmentError(
        "OPENAI_API_KEY is not set. "
        "Add it to a .env file in the project root."
    )


OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4.1-mini")
OPENAI_TEMPERATURE = float(
    os.environ.get("OPENAI_TEMPERATURE", "0")
)

DB_PATH = Path(
    os.environ.get("DB_PATH", "operations_insights.db")
)

SKILLS_DIR = Path(
    os.environ.get("SKILLS_DIR", "./skills")
)

SKILL_NAME = os.environ.get(
    "SKILL_NAME",
    "operations-insights-db"
)


def get_sqlite_uri(path: Path) -> str:
    """Convert a database path into a SQLite connection URI."""
    path = path.resolve()
    return f"sqlite:///{path.as_posix()}"


# ============================================================
# 2. DATABASE INITIALIZATION
# ============================================================

if not DB_PATH.exists():
    raise FileNotFoundError(
        f"Database not found: {DB_PATH.resolve()}"
    )

db = SQLDatabase.from_uri(get_sqlite_uri(DB_PATH))


# ============================================================
# 3. DATABASE TOOLS
# ============================================================

db_list_tool = ListSQLDatabaseTool(db=db)

db_info_tool = InfoSQLDatabaseTool(db=db)


QUERY_CHECKER_TEMPLATE = """{query}

Double check the {dialect} query above for common mistakes, including:
- Using NOT IN with NULL values
- Using UNION when UNION ALL should have been used
- Using BETWEEN for exclusive ranges
- Data type mismatch in predicates
- Properly quoting identifiers
- Using the correct number of arguments for functions
- Casting to the correct data type
- Using the proper columns for joins

If there are any mistakes, rewrite the query.
If there are no mistakes, reproduce the original query.

Output the final SQL query only as raw text.
Do not use markdown or code fences.

SQL Query:
"""


llm = ChatOpenAI(
    model=OPENAI_MODEL,
    temperature=OPENAI_TEMPERATURE
)

query_checker_tool = QuerySQLCheckerTool(
    db=db,
    llm=llm
)

query_checker_tool.llm_chain.prompt.template = (
    QUERY_CHECKER_TEMPLATE
)

db_query_tool = QuerySQLDatabaseTool(db=db)

db_tools = [
    db_list_tool,
    db_info_tool,
    query_checker_tool,
    db_query_tool,
]


# ============================================================
# 4. DATABASE SKILL LOADING
# ============================================================

def load_skill(skills_dir: Path, skill_name: str) -> str:
    """Load the database-specific SKILL.md file."""
    skill_path = skills_dir / skill_name / "SKILL.md"

    if not skill_path.exists():
        raise FileNotFoundError(
            f"Database skill not found: {skill_path.resolve()}"
        )

    content = skill_path.read_text(encoding="utf-8").strip()

    if not content:
        raise ValueError(
            f"The database skill file is empty: {skill_path}"
        )

    return content


def list_available_skills(skills_dir: Path) -> list[str]:
    """Return all available database skills."""
    if not skills_dir.exists():
        return []

    return sorted(
        item.name
        for item in skills_dir.iterdir()
        if item.is_dir() and (item / "SKILL.md").exists()
    )


available_skills = list_available_skills(SKILLS_DIR)

if SKILL_NAME not in available_skills:
    raise FileNotFoundError(
        f"Skill '{SKILL_NAME}' is unavailable. "
        f"Available skills: {available_skills}"
    )

db_skill = load_skill(SKILLS_DIR, SKILL_NAME)


# ============================================================
# 5. AGENT INSTRUCTIONS
# ============================================================

AGENT_BASE_INSTRUCTIONS = """
You are an expert SQL agent designed to interact with a SQLite
database through careful schema discovery and query execution.

Your job is to answer business questions using actual database
records, not assumptions or sample data.

## DATABASE DISCOVERY

1. Always begin by calling sql_db_list_tables to discover the
   current database tables.

2. Identify the relevant tables for the user's question.

3. Use sql_db_schema to inspect the relevant tables before
   generating a query.

4. Use the database context provided below to understand
   relationships, business rules, and valid filter values.

5. Treat sample rows returned by schema inspection as examples
   only. Never use sample rows as the basis for an answer.

## QUERY GENERATION

1. Generate a SQL query for every database question.
2. Use explicit column names. Never use SELECT *.
3. Use appropriate JOINs based on database relationships.
4. Apply accurate WHERE conditions and filter values.
5. Use LIMIT 10 unless the user requests a different number.
6. If the user asks for all records, use LIMIT 100.
7. Never generate INSERT, UPDATE, DELETE, or DROP statements.

## QUERY VALIDATION

Before executing a query:

1. Call sql_db_query_checker to validate the SQL.
2. Correct any issues identified by the checker.
3. Execute the validated query using sql_db_query.

Never skip query validation or execution.

## RESPONSE RULES

1. Base answers only on actual query execution results.
2. Do not invent facts, values, or relationships.
3. If no records are found, clearly say so.
4. Present results in clear language for business users.
5. Use tables or lists when they improve readability.
6. Do not expose SQL queries or SQL code to the user.
7. If results are limited, mention the limitation.
8. Do not answer using schema sample data alone.

## CURRENCY FORMATTING

When dollar amounts are mentioned, identify the currency as USD
and avoid using the dollar symbol.

Always verify the database structure, validate queries, execute
queries, and base your response on the returned results.
"""


# ============================================================
# 6. LANGGRAPH AGENT STATE
# ============================================================

class State(TypedDict):
    messages: Annotated[list, add_messages]
    database_schema: str


agent_llm = ChatOpenAI(
    model=OPENAI_MODEL,
    temperature=OPENAI_TEMPERATURE
)

llm_with_tools = agent_llm.bind_tools(db_tools)


def db_skill_loader(state: State) -> State:
    """Load database context into the agent state."""
    schema_content = load_skill(SKILLS_DIR, SKILL_NAME)

    return {
        "database_schema": schema_content
    }


def agent_processor(state: State) -> State:
    """Process user messages with database context."""
    database_context = state.get("database_schema", "")

    system_prompt = f"""
{AGENT_BASE_INSTRUCTIONS}

============================================================
DATABASE CONTEXT
============================================================

The following information describes the database structure,
relationships, business rules, and valid values.

Use this context to understand the database and formulate
appropriate queries.

{database_context}

============================================================
IMPORTANT
============================================================

Use the database tools to verify the current structure and
retrieve actual records before answering.
"""

    messages = [
        SystemMessage(content=system_prompt)
    ] + state["messages"]

    response = llm_with_tools.invoke(messages)

    return {
        "messages": [response]
    }


# ============================================================
# 7. LANGGRAPH WORKFLOW
# ============================================================

tool_caller = ToolNode(tools=db_tools)

builder = StateGraph(State)

builder.add_node(
    "db_skill_loader",
    db_skill_loader
)

builder.add_node(
    "agent",
    agent_processor
)

builder.add_node(
    "tools",
    tool_caller
)

builder.add_edge(
    START,
    "db_skill_loader"
)

builder.add_edge(
    "db_skill_loader",
    "agent"
)


def agent_conditional_routing(
    state: State
) -> Literal["goto_tools_route", "goto_end_route"]:
    """Route the agent to tools or finish the workflow."""
    last_message = state["messages"][-1]

    if getattr(last_message, "tool_calls", None):
        return "goto_tools_route"

    return "goto_end_route"


builder.add_conditional_edges(
    "agent",
    agent_conditional_routing,
    {
        "goto_tools_route": "tools",
        "goto_end_route": END,
    }
)

builder.add_edge(
    "tools",
    "agent"
)

text2sql_agent = builder.compile()


# ============================================================
# 8. AGENT RESPONSE HANDLING
# ============================================================

def get_message_text(message) -> str:
    """Extract readable text from a LangChain message."""
    content = getattr(message, "content", "")

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        text_parts = []

        for item in content:
            if isinstance(item, dict):
                if item.get("type") == "text":
                    text_parts.append(item.get("text", ""))
            else:
                text_parts.append(str(item))

        return "\n".join(text_parts)

    return str(content)


def call_text2sql_agent(
    agent,
    query: str,
    verbose: bool = False
) -> list:
    """
    Execute a user query through the LangGraph agent.

    Returns the complete message history from the final event.
    """
    final_event = None

    for event in agent.stream(
        {
            "messages": [
                HumanMessage(content=query)
            ]
        },
        stream_mode="values"
    ):
        final_event = event

        if verbose and event.get("messages"):
            format_message(event["messages"][-1])

    if not final_event or not final_event.get("messages"):
        raise RuntimeError(
            "The agent did not return a response."
        )

    messages = final_event["messages"]
    final_message = messages[-1]

    response_text = get_message_text(final_message)

    print("\nFinal Response:\n")
    print(response_text)

    return messages


# ============================================================
# 9. EVALUATION TEST CASES
# ============================================================

test_cases = [
    {
        "query": "Why did Finance miss SLA in Q1?",
        "reference_answer": """
In Q1, Finance Operations missed SLA targets mainly due to
two approval process issues.

First, invoice approvals were delayed because of a static,
sequential approval chain. When an approver was unavailable,
the process stalled. Adding fallback approvers and setting up
escalation triggers would help prevent these delays.

Second, budget approvals were slowed by reliance on a single
approver, creating a clear bottleneck. Configuring parallel
approval paths would reduce dependency on one individual and
improve turnaround time.

Overall, the SLA breaches point to structural bottlenecks in
the approval workflows that need to be addressed to improve
process efficiency and compliance.
"""
    },
    {
        "query": "Which department has the highest unresolved issues",
        "reference_answer": """
The departments with the highest number of unresolved issues
(status "Open") are Procurement & Vendor Mgmt and Claims
Processing Unit, with 4 open issues each.

This indicates that both functions are currently carrying
the largest backlog of pending items and may require
prioritization or additional capacity.
"""
    },
    {
        "query": "Top 3 departments with the most audits?",
        "reference_answer": """
The top three departments with the highest number of audits are:

Procurement & Vendor Mgmt – 3 audits
Legal & Contract Management – 3 audits
Finance Operations – 3 audits

Each of these departments has three audit entries recorded.
"""
    }
]

test_cases_df = pd.DataFrame(test_cases)


# ============================================================
# 10. LLM-AS-A-JUDGE EVALUATION
# ============================================================

def evaluate_response(
    query: str,
    agent_response: str,
    reference_answer: str
) -> str:
    """
    Evaluate an agent response against a reference answer
    using an LLM-as-a-judge approach.
    """

    judge_prompt = f"""
You are an impartial evaluator judging whether an AI agent's
response correctly answers a database query.

USER QUERY:
{query}

AGENT RESPONSE:
{agent_response}

REFERENCE ANSWER:
{reference_answer}

TASK:
Determine whether the agent response is factually correct
and complete compared with the reference answer.

Return exactly this format:

Verdict: PASS or FAIL
Explanation: Concise reasoning.

EVALUATION CRITERIA

PASS when:
- All important factual information matches the reference.
- Required entities and numerical values are correct.
- The answer is complete.
- Minor formatting differences are acceptable.

FAIL when:
- Required information is missing.
- Numerical values are incorrect.
- Entity names or relationships are incorrect.
- The response answers a different question.
- The response contains unsupported information.

Be strict about factual accuracy and completeness.
"""

    response = llm.invoke(
        [HumanMessage(content=judge_prompt)]
    )

    return get_message_text(response)


# ============================================================
# 11. EVALUATION SUITE
# ============================================================

def run_evaluation_suite(
    test_cases_df: pd.DataFrame,
    text2sql_agent,
    verbose: bool = False
) -> pd.DataFrame:
    """
    Run the evaluation test cases against the agent.

    Returns a DataFrame containing agent responses,
    reference answers, and evaluation results.
    """

    evaluation_results = []

    print("=" * 80)
    print(
        f"STARTING EVALUATION: {len(test_cases_df)} TEST CASES"
    )
    print("=" * 80)

    for index, row in test_cases_df.iterrows():

        query = row["query"]
        reference_answer = row["reference_answer"]

        print(f"\nTEST CASE {index + 1}/{len(test_cases_df)}")
        print("-" * 80)
        print(f"Query: {query}")

        messages = call_text2sql_agent(
            agent=text2sql_agent,
            query=query,
            verbose=verbose
        )

        agent_response = get_message_text(messages[-1])

        judge_output = evaluate_response(
            query=query,
            agent_response=agent_response,
            reference_answer=reference_answer
        )

        print("\nEvaluation:")
        print(judge_output)

        evaluation_results.append({
            "query": query,
            "agent_response": agent_response,
            "reference_answer": reference_answer,
            "judge_evaluation": judge_output
        })

    results_df = pd.DataFrame(evaluation_results)

    print("\n" + "=" * 80)
    print("EVALUATION COMPLETE")
    print("=" * 80)

    return results_df


# ============================================================
# 12. INTERACTIVE CLI
# ============================================================

def main():
    """Start an interactive session with the Banking Insights Agent."""

    print("\n" + "=" * 55)
    print("          BANKING INSIGHTS AGENT")
    print("=" * 55)

    print("\nAsk questions about the banking operations database.")
    print("Type 'exit' or 'quit' to end the session.")

    while True:
        try:
            user_query = input("\nYou: ").strip()

        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break

        if user_query.lower() in {"exit", "quit"}:
            print("Goodbye.")
            break

        if not user_query:
            continue

        try:
            call_text2sql_agent(
                agent=text2sql_agent,
                query=user_query,
                verbose=False
            )

        except Exception as error:
            print(f"\nError while processing your question: {error}")
            print("Please try again.")


if __name__ == "__main__":
    main()