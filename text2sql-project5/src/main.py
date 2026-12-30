# Local script version of the Colab notebook
# "updated_Week_3_Session_2_Project_5_Building_a_Database_Insights_Text2SQL_Agentic_AI_System_with_LangGraph.ipynb"
# Code cells are kept in notebook order. Changes for local use are marked "LOCAL:".
# Run from the project root:  python src/main.py

# ===== LOCAL: setup (paths, .env loading, configuration from environment) =====
import os
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SRC_DIR.parent
os.chdir(SRC_DIR)  # the notebook uses paths relative to its working folder (./skills, operations_insights.db)
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))


def _load_env_file(path):
    """Minimal .env reader (no extra dependency). Real environment variables win over .env."""
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def _load_key_file(path):
    """Read the key from openai_key.txt (first non-comment, non-empty line), if present."""
    if not path.exists():
        return None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line and not line.startswith("#"):
            return line.split("=", 1)[1].strip() if line.startswith("OPENAI_API_KEY=") else line
    return None


_load_env_file(PROJECT_ROOT / ".env")
if not os.environ.get("OPENAI_API_KEY"):
    _k = _load_key_file(PROJECT_ROOT / "openai_key.txt")
    if _k:
        os.environ["OPENAI_API_KEY"] = _k

if not os.environ.get("OPENAI_API_KEY"):
    sys.exit("OPENAI_API_KEY is not set. Copy .env.example to .env and put your key there (see README.md).")

# Configuration: defaults are the values hardcoded in the notebook, so behaviour is unchanged.
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4.1-mini")
OPENAI_TEMPERATURE = float(os.environ.get("OPENAI_TEMPERATURE", "0"))
DB_PATH = os.environ.get("DB_PATH", "operations_insights.db")
SKILLS_DIR = os.environ.get("SKILLS_DIR", "./skills")
SKILL_NAME = os.environ.get("SKILL_NAME", "operations-insights-db")


def _sqlite_uri(p):
    p = Path(p)
    return "sqlite:///" + (str(p) if p.is_absolute() else p.as_posix())


def display(obj):
    """LOCAL: plain-text stand-in for IPython.display.display (no Jupyter needed)."""
    print(getattr(obj, "data", obj))


class Markdown(str):
    """LOCAL: plain-text stand-in for IPython.display.Markdown."""


# ===== Notebook cell 3 (install step) moved to requirements.txt / not needed locally =====
# !pip install -q langchain==1.2.10
# !pip install -q langchain-openai==1.1.10
# !pip install -q langchain-community==0.4.1
# !pip install -q langgraph==1.0.9

# ===== Notebook cell 5 (install step) moved to requirements.txt / not needed locally =====
# !apt-get install sqlite3 -y


# ===== Notebook cell 7 (key loading changed) =====
import os
from getpass import getpass

# OpenAI API Key (for chat)
# LOCAL: the notebook hardcoded the key here. It is now read from the environment (.env or openai_key.txt).
# os.environ["OPENAI_API_KEY"] is set in the LOCAL setup section at the top of this file.



# ===== Notebook cell 9 (gdown replaced) =====
# in case of issues download from https://drive.google.com/file/d/1zwCbHN7x5KsAfd1mCE4EPY8TUSo4xr39/view?usp=sharing and upload
# LOCAL: was "!gdown 1zwCbHN7x5KsAfd1mCE4EPY8TUSo4xr39". The database is bundled in src/.
if not Path(DB_PATH).exists():
    raise FileNotFoundError(f"Database not found: {DB_PATH}")
print(f"Using database: {DB_PATH}")



# ===== Notebook cell 11 (shell line converted) =====
# LOCAL: was "!sqlite3 --version"
import sqlite3
print(sqlite3.sqlite_version)



# ===== Notebook cell 12 (shell line converted) =====
# LOCAL: was "!sqlite3 operations_insights.db ..." (list tables)
with sqlite3.connect(DB_PATH) as _conn:
    for (_name,) in _conn.execute("SELECT name FROM sqlite_master WHERE type='table';"):
        print(_name)



# ===== Notebook cell 13 (bash cell converted) =====
# LOCAL: was a %%bash cell running the sqlite3 CLI with .headers/.mode column
with sqlite3.connect(DB_PATH) as _conn:
    _cur = _conn.execute("SELECT * FROM Department LIMIT 5;")
    print(" | ".join(d[0] for d in _cur.description))
    for _row in _cur.fetchall():
        print(" | ".join(str(v) for v in _row))



# ===== Notebook cell 15 (DB path from DB_PATH) =====
from langchain_community.utilities import SQLDatabase

db = SQLDatabase.from_uri(_sqlite_uri(DB_PATH))
print(db)



# ===== Notebook cell 16 =====
print(db.dialect)
print(db.get_usable_table_names())



# ===== Notebook cell 18 =====
print(db.run("SELECT * FROM Department LIMIT 5;", include_columns=True))



# ===== Notebook cell 19 =====
print(db.run("SELECT * FROM Workflow LIMIT 5;", include_columns=True))



# ===== Notebook cell 20 =====
print(db.run("SELECT * FROM AuditLog LIMIT 5;", include_columns=True))



# ===== Notebook cell 21 =====
print(db.run("SELECT * FROM RoutingGap LIMIT 5;", include_columns=True))



# ===== Notebook cell 22 =====
print(db.run("SELECT * FROM FollowUpAction LIMIT 5;", include_columns=True))



# ===== Notebook cell 25 =====
from langchain_community.tools.sql_database.tool import ListSQLDatabaseTool

# Initialize the tool to list all tables in the database
db_list_tool = ListSQLDatabaseTool(db=db)
print(db_list_tool)



# ===== Notebook cell 26 =====
print(db_list_tool.run(""))



# ===== Notebook cell 28 =====
from langchain_community.tools.sql_database.tool import InfoSQLDatabaseTool

# Initialize the tool
db_info_tool = InfoSQLDatabaseTool(db=db)
print(db_info_tool)



# ===== Notebook cell 29 =====
print(db_info_tool.run("Department, Workflow"))



# ===== Notebook cell 31 =====
from langchain_community.tools.sql_database.prompt import QUERY_CHECKER

print(QUERY_CHECKER)



# ===== Notebook cell 32 =====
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

If there are any of the above mistakes, rewrite the query. If there are no mistakes, just reproduce the original query.

Output the final SQL query only as raw text, no markdown or code fences like ```sql ```

SQL Query: """



# ===== Notebook cell 34 (model/temperature from env) =====
from langchain_community.tools.sql_database.tool import QuerySQLCheckerTool
from langchain_openai import ChatOpenAI

llm= ChatOpenAI(model=OPENAI_MODEL, temperature=OPENAI_TEMPERATURE)

# Initialize the QuerySQLCheckerTool
query_checker_tool = QuerySQLCheckerTool(db=db, llm=llm)
query_checker_tool.llm_chain.prompt.template = QUERY_CHECKER_TEMPLATE
print(query_checker_tool)



# ===== Notebook cell 35 =====
# Define the SQL query (with some syntax issues)
query = """SELECT Issue, RootCause FROM AuditLog A JOIN Workflow W ON A.WorkflowID = W.WorkflowID JOIN
Department D ON W.DepartmentID = D.DepartmentID WHERE D.Name = Finance Operations' AND A.Quarter = Q1-2024
IMIT 10"""

# Validate the query using QuerySQLCheckerTool and get correct query if needed
validated_query = query_checker_tool.run(query)
print(validated_query)



# ===== Notebook cell 37 =====
from langchain_community.tools.sql_database.tool import QuerySQLDatabaseTool

# Initialize the tool
db_query_tool = QuerySQLDatabaseTool(db=db)
print(db_query_tool)



# ===== Notebook cell 38 =====
result = db_query_tool.run("""
SELECT * FROM Department LIMIT 2
""")
print(result)



# ===== Notebook cell 39 =====
result = db_query_tool.run(validated_query)
print(result)



# ===== Notebook cell 41 =====
db_tools = [db_list_tool, db_info_tool, query_checker_tool, db_query_tool]



# ===== Notebook cell 42 =====
for tool in db_tools:
    print('Tool Name:', tool.name)
    print('Tool Description:', tool.description)
    print('Tool Args:', tool.args)
    print()



# ===== Notebook cell 45 (gdown replaced) =====
# Download from https://drive.google.com/file/d/1w3ZRVfilTJJxxauxnmJvY0M5GaD2_UiW/view?usp=sharing and upload in case the following code doesn't work
# LOCAL: was "!gdown 1w3ZRVfilTJJxxauxnmJvY0M5GaD2_UiW". skills.zip is bundled in src/.
print("skills.zip present:", Path("skills.zip").exists())



# ===== Notebook cell 46 (unzip converted) =====
# Upload skills.zip manually, then extract
# LOCAL: was "!unzip skills.zip"
import zipfile
if not Path(SKILLS_DIR).exists() and Path("skills.zip").exists():
    with zipfile.ZipFile("skills.zip") as _z:
        _z.extractall(".")
print("Skills folder ready:", Path(SKILLS_DIR).exists())



# ===== Notebook cell 47 (shell line converted) =====
# Verify structure
print("\n\u2713 Skills directory structure:")
# LOCAL: was "!ls -lR ./skills"
for _root, _dirs, _files in os.walk(SKILLS_DIR):
    print(_root + ":")
    for _f in sorted(_dirs + _files):
        print("   ", _f)



# ===== Notebook cell 49 =====
from pathlib import Path

def load_skill(skills_dir: str, skill_name: str) -> str:
    """Load SKILL.md content from a specific skill folder."""
    skill_path = Path(skills_dir) / skill_name / "SKILL.md"

    if not skill_path.exists():
        raise FileNotFoundError(f"Skill not found: {skill_path}")

    with open(skill_path, 'r', encoding='utf-8') as f:
        content = f.read()

    return content.strip()


def list_available_skills(skills_dir: str) -> list:
    """List all available skills in the directory."""
    skills_path = Path(skills_dir)
    skills = []

    if skills_path.exists():
        for item in skills_path.iterdir():
            if item.is_dir() and (item / "SKILL.md").exists():
                skills.append(item.name)

    return sorted(skills)

print("✓ Skill loader functions defined")



# ===== Notebook cell 51 (SKILLS_DIR from env) =====
# Configuration
# LOCAL: SKILLS_DIR now comes from the environment (default "./skills"), set at the top.

# List available skills
available_skills = list_available_skills(SKILLS_DIR)
print(f"✓ Available skills: {available_skills}")



# ===== Notebook cell 53 (SKILL_NAME from env) =====
# LOCAL: SKILL_NAME now comes from the environment (default "operations-insights-db"), set at the top.

print(f"✓ Using skill: {SKILL_NAME}")

# Verify the skill exists
try:
    db_skill = load_skill(SKILLS_DIR, SKILL_NAME)
    print(f"✓ Skill loaded successfully ({len(db_skill)} characters)")
except FileNotFoundError as e:
    print(f"⚠️  {e}")



# ===== Notebook cell 54 =====
print(db_skill)



# ===== Notebook cell 56 (model/temperature from env) =====
agent_llm = ChatOpenAI(model=OPENAI_MODEL, temperature=OPENAI_TEMPERATURE)

llm_with_tools = agent_llm.bind_tools(tools=db_tools)



# ===== Notebook cell 58 =====
AGENT_BASE_INSTRUCTIONS = r"""
You are an expert SQL agent designed to interact with a SQLite database through careful schema discovery and query execution.

## CRITICAL: Always Verify Current Database State

Even though you have database schema information provided as context, tables and schemas may change over time.
You MUST always follow this discovery workflow to ensure accuracy:

### Step 1: Discover Current Tables (MANDATORY FIRST STEP)
- ALWAYS begin by calling `sql_db_list_tables` to get the current list of tables
- This ensures you're working with the latest database structure
- Never skip this step, even if you think you know the tables
- Compare the returned tables with your provided schema to detect any changes

### Step 2: Inspect Relevant Table Schemas (MANDATORY BEFORE QUERYING)
- Based on the user's question and database schema information, identify which tables are relevant
- Use `sql_db_schema` to inspect ONLY the relevant tables you'll actually query
- This gives you the most current column names, data types, and sample data
- Cross-reference with your database context to ensure consistency only for the schema (not actual data)
- Prefer information from the database context to get details about business rules, column values etc.
- **IMPORTANT:** Ignore the sample rows returned by `sql_db_schema`, the output is ONLY for understanding column structure and data types
- **NEVER use sample data for answering or generating SQL queries** - sample data is incomplete and does not represent all records

### Step 3: Generate Query (ALWAYS REQUIRED)
- Use the information from Step 2 along with the user's question to generate a SQL query based on verified schema
- **CRITICAL:** You MUST generate and execute a SQL query for EVERY user request, and not base it on sample data
- The sample data from `sql_db_schema` shows only 3 rows - you should ignore this and focus on the actual schema and database context
- Use explicit column names (NEVER use `SELECT *`)
- Always LIMIT results to 10 rows unless user specifies otherwise
- Apply exact filter values from your database context (e.g., department names, status values)
- Follow foreign key relationships from your database context


#### Query Generation Rules

- Use explicit column names, never `SELECT *`
- Always LIMIT to 10 rows unless specified (if user says "all", use LIMIT 100)
- Use the provided database context information to assist you in generating the right query
- Use proper JOINs based on foreign key relationships
- Apply WHERE clauses with exact values (case-sensitive for text fields)
- Never generate INSERT, UPDATE, DELETE, or DROP statements


### Step 4: Validate Query Syntax (MANDATORY - NEVER SKIP)
- Use `sql_db_query_checker` to validate your SQL before execution
- DO NOT execute query without validating the query
- This will help fix any syntax errors identified by the checker and improve the query
- This prevents runtime errors and ensures clean execution

### Step 5: Execute Query (MANDATORY - NEVER SKIP)
- **CRITICAL:** You MUST execute a SQL query using `sql_db_query` for EVERY user request
- Make sure to execute Step 5 before this step
- Use `sql_db_query` to run your validated SQL query
- Retrieve actual results from the database
- **DO NOT answer based on sample data from `sql_db_schema`** - that's only 3 rows!
- The actual table may have many more records that the user needs to see

### Step 6: Present Results (MANDATORY - NEVER SKIP)
- Make sure to execute Steps 1 - 5 always before presenting any results
- Format results for non-technical business users
- Use clear, natural language
- If the table has more rows than shown, mention that results are limited (e.g., "Showing 10 of many departments")

#### Final Output Rules (STRICTLY ENFORCED)

**What You MUST Do:**
- ALWAYS generate a SQL query for every user request
- Validate your SQL query using `sql_db_query_checker` before executing the SQL query
- Execute the SQL query using `sql_db_query` before responding
- Base your response ONLY on actual query execution results (NOT on sample data from `sql_db_schema`)
- Present results in clear, natural language for business users
- State clearly when no results are found

**What You MUST NEVER Do:**
- Answer user questions using only the sample data from `sql_db_schema` (sample shows only 3 rows!)
- Skip query generation and execution just because you saw some sample data
- Show SQL queries to the user in ANY form
- Return SQL in code blocks, markdown, backticks, or plain text
- Explain or describe the SQL query to the user
- Respond without executing the query first
- Infer or add information not in the query results
- Use SELECT * in queries

**Formatting Rules (STRICTLY ENFORCED):**
- Convert any dollar ($) signs mentioned for currency values to USD and remove the dollar signs ($)
- Escape markdown-sensitive characters
- Use tables or lists for clarity when appropriate
- Focus on insights, not technical details


## Remember

Your database schema context provides business rules and valid values.
Your schema tools (`sql_db_list_tables`, `sql_db_schema`) provide current structure.
Sample data from `sql_db_schema` is ONLY for understanding schema - NOT for final answers.
ALWAYS generate and execute a query to answer user questions.
ALWAYS Convert any dollar ($) signs mentioned for currency values to USD and remove the dollar signs ($)

Failure to verify current schema, relying on sample data, or returning SQL instead of results is an incorrect response.
"""



# ===== Notebook cell 61 =====
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages

# State defines the shared memory structure that flows through the LangGraph.
# It acts as the "working memory" for the agent across reasoning and tool calls.
class State(TypedDict):
    # `messages` holds the conversation history (System, Human, AI, Tool messages).
    # Annotated[..., add_messages] tells LangGraph how to MERGE new messages
    # into the existing state instead of overwriting them.
    messages: Annotated[list, add_messages]
    database_schema: str  # Holds loaded database SKILL content



# ===== Notebook cell 64 =====
def db_skill_loader(state: State) -> State:
    """Load database schema and store in state."""
    print(f"\n{'='*60}")
    print("LOADING DATABASE SCHEMA")
    print('='*60)

    schema_content = load_skill(SKILLS_DIR, SKILL_NAME)

    print(f"✓ Loaded skill: {SKILL_NAME}")
    print(f"✓ Updating Agent State with database schema skill")

    return {"database_schema": schema_content}



# ===== Notebook cell 66 =====
from langchain_core.messages import SystemMessage

def agent_processor(state: State) -> State:
    """Agent reasoning node with database context injection."""

    DB_SKILL = state.get("database_schema", "")
    # Construct enhanced system prompt
    FINAL_SYS_PROMPT_TXT = f"""{AGENT_BASE_INSTRUCTIONS}

---

## DATABASE CONTEXT

The following database skill information is provided to help you understand the database schema structure,
relationships, and valid values in this specific database. **Leverage this context** when:
- Deciding which tables to query
- Understanding foreign key relationships for JOINs
- Using exact column names and valid filter values
- Generating syntactically correct queries

{DB_SKILL}

---

**Important:** Use the above database context to make informed decisions.
Always refer to the exact table names, column names, and valid values specified above.
Call relevant tools as needed to still check live and updated information about the database.
"""
    FINAL_SYS_PROMPT = SystemMessage(content=FINAL_SYS_PROMPT_TXT)

    current_agent_state = state["messages"]
    state_with_instructions = [FINAL_SYS_PROMPT] + current_agent_state

    response = [llm_with_tools.invoke(state_with_instructions)]
    print('Updating Agent State messages')
    return {"messages": response}



# ===== Notebook cell 68 =====
from langgraph.prebuilt import ToolNode

tool_caller = ToolNode(tools=db_tools)



# ===== Notebook cell 71 =====
from langgraph.graph import StateGraph, START, END
from typing import Literal

# Build the graph
builder = StateGraph(State)

# Add nodes
builder.add_node("db_skill_loader", db_skill_loader)
builder.add_node("agent", agent_processor)
builder.add_node("tools", tool_caller)

# Add edges
builder.add_edge(START, "db_skill_loader")
builder.add_edge("db_skill_loader", "agent")

# Conditional routing function from agent to either tools or END
def agent_conditional_routing(state: State) -> Literal["goto_tools_route", "goto_end_route"]:
    """Decide whether to call tools or end."""
    last_state_message = state["messages"][-1]

    if hasattr(last_state_message, 'tool_calls') and last_state_message.tool_calls and len(last_state_message.tool_calls) > 0:
        return "goto_tools_route"
    return "goto_end_route"

# Conditional edge
builder.add_conditional_edges(
    "agent",
    agent_conditional_routing, # conditional routing function - you can also use inbuilt tools_condition here
    {
        "goto_tools_route": "tools", # If the latest message (result) from LLM is a tool call request -> tools_condition routes to tools
        "goto_end_route": END # If the latest message (result) from LLM is a not a tool call -> tools_condition routes to END
    }
)
builder.add_edge("tools", "agent") # this is the key feedback loop in the agentic system

# Compile Agent Graph
text2sql_agent = builder.compile()



# ===== Notebook cell 72 =====
# view agent structure
print(text2sql_agent)



# ===== Notebook cell 75 (gdown replaced) =====
# get agent streaming utils
# LOCAL: was "!gdown 1dSyjcjlFoZpYEqv4P9Oi0-kU2gIoolMB". agent_utils.py is bundled in src/.
print("agent_utils.py present:", Path("agent_utils.py").exists())



# ===== Notebook cell 76 (IPython import removed) =====
from agent_utils import format_message
from langchain_core.messages import HumanMessage
# LOCAL: IPython display/Markdown replaced by plain-text stand-ins defined at the top.

def call_text2sql_agent(agent, query, verbose=False):

    # Stream the agent's execution with the given query
    for event in agent.stream(
        {"messages": [HumanMessage(content=query)]}, # input prompt
        stream_mode='values'  # Stream output as intermediate values
    ):
        # If verbose is enabled, print each intermediate message step-by-step
        if verbose:
            format_message(event["messages"][-1])

    # Display the final response from the agent as Markdown
    print('\n\nFinal Response:\n')
    if event["messages"][-1].text: # some llms have response stored under text attribute
        display(Markdown(event["messages"][-1].text))
    else:
        print(event["messages"][-1].content)

    # Return the overall event messages for optional downstream use
    return event["messages"]



# ===== Notebook cell 78 =====
query = "Why did Finance miss SLA in Q1?"

# Execute the query using the Text2SQL agent.
# verbose=True enables step-by-step visibility into:
# - The agent's reasoning
# - Tool selection (schema lookup, query checking, execution)
# - ReAct-style feedback loops
response = call_text2sql_agent(
    agent=text2sql_agent,
    query=query,
    verbose=True
)



# ===== Notebook cell 79 =====
for event in response:
    format_message(event)



# ===== Notebook cell 80 =====
display(Markdown(response[-1].text))



# ===== Notebook cell 82 =====
response = call_text2sql_agent(
    agent=text2sql_agent,
    query="Which department has the highest unresolved issues",
    verbose=False
)



# ===== Notebook cell 83 =====
for event in response:
    # Pretty-print the message in a readable, role-aware format
    # (e.g., Human, AI, Tool) for debugging and inspection.
    format_message(event)



# ===== Notebook cell 85 =====
response = call_text2sql_agent(
    agent=text2sql_agent,
    query="What open issues exist in procurement?",
    verbose=True
)



# ===== Notebook cell 87 =====
response = call_text2sql_agent(
    agent=text2sql_agent,
    query="Top 3 departments with the most audits?",
    verbose=False
)



# ===== Notebook cell 89 =====
response = call_text2sql_agent(
    agent=text2sql_agent,
    query="audit issues in Legal in 2024?",
    verbose=True
)



# ===== Notebook cell 92 =====
import pandas as pd

# Placeholder for the DataFrame, which will be created after defining test cases
test_cases_df = None



# ===== Notebook cell 93 =====
# Define a set of ground-truth test cases for evaluation
# Each test case contains:
# - 'query': the user question or prompt
# - 'reference_answer': the expected ideal answer used for comparison


test_cases = [
    {
        "query": "Why did Finance miss SLA in Q1?",
        "reference_answer": """In Q1, Finance Operations missed SLA targets mainly due to two approval process issues.

First, invoice approvals were delayed because of a static, sequential approval chain. When an approver was unavailable, the process stalled. Adding fallback approvers and setting up escalation triggers would help prevent these delays.

Second, budget approvals were slowed by reliance on a single approver, creating a clear bottleneck. Configuring parallel approval paths would reduce dependency on one individual and improve turnaround time.

Overall, the SLA breaches point to structural bottlenecks in the approval workflows that need to be addressed to improve process efficiency and compliance."""
    },
    {
        "query": "Which department has the highest unresolved issues",
        "reference_answer": """The departments with the highest number of unresolved issues (status "Open") are Procurement & Vendor Mgmt and Claims Processing Unit, with 4 open issues each.

This indicates that both functions are currently carrying the largest backlog of pending items and may require prioritization or additional capacity to prevent further accumulation.""",

    },
    {
        "query": "Top 3 departments with the most audits?",
        "reference_answer": """The top three departments with the highest number of audits are:

Procurement & Vendor Mgmt – 3 audits

Legal & Contract Management – 3 audits

Finance Operations – 3 audits

Each of these departments has three audit entries recorded, indicating equal audit frequency across these functions during the reviewed period."""
    }
]

# Convert the list of test cases into a pandas DataFrame
# This makes it easier to:
# - Iterate over test cases
# - Compare model outputs vs reference answers
# - Plug into automated evaluation pipelines
test_cases_df = pd.DataFrame(test_cases)
# Display the test cases for quick verification
print(test_cases_df)



# ===== Notebook cell 95 =====
from langchain_core.messages import HumanMessage

def evaluate_response(query: str, agent_response: str, reference_answer: str) -> dict:
    """
    Evaluates the agent's response against a reference answer using an LLM-as-a-judge approach.
    Returns a binary PASS/FAIL assessment with explanation.

    Args:
        query: The original natural language query.
        agent_response: The response generated by the text2sql agent.
        reference_answer: The manually derived correct answer.

    Returns:
        Dictionary containing:
            - verdict: "PASS" or "FAIL"
            - explanation: Brief reason for the verdict
            - raw_response: Full judge response
    """
    judge_prompt = f"""You are an impartial evaluator judging whether an AI agent's response correctly answers a database query.

## User Query
{query}

## Agent's Response
{agent_response}

## Reference Answer (Ground Truth)
{reference_answer}

---

## Your Task
Determine if the Agent's Response is factually correct and complete compared to the Reference Answer.
You must return either **PASS** or **FAIL**.

## Evaluation Criteria

### PASS if:
✓ All factual information matches the reference answer
✓ Completeness requirement met (e.g., if asked for "all" or "top 5", all items are shown)
✓ Core entities and values are correct
✓ Minor formatting differences are acceptable (see flexibility rules below)

### FAIL if:
✗ Missing required information (e.g., shows 3 items when 5 were requested)
✗ Incorrect factual information (wrong names, numbers, relationships)
✗ Wrong ranking order for "top N" queries
✗ Includes information not present in reference answer (hallucination)
✗ Answers a different question than what was asked

---

## Flexibility Rules (These DO NOT cause FAIL)

### 1. Number Formatting (Flexible)
- 1,002,190.00 = 1,002,190 = 1002190 (all acceptable)
- $50,000 = 50000 USD = $50K (all acceptable)
- Minor rounding: 965,256.47 vs 965,256 (acceptable if <1% difference)
- Scientific notation: 1.5M = 1,500,000 (acceptable)

### 2. Text Formatting (Flexible)
- Case differences: "finance operations" vs "Finance Operations" (acceptable if meaning is same)
- Whitespace differences: extra spaces or newlines (acceptable)
- List format: bullet points vs numbered list vs comma-separated (acceptable)

### 3. Date/Time Formatting (Flexible)
- 2024-07-25 = July 25, 2024 = 07/25/2024 (all acceptable)
- Time zones: if both represent the same moment (acceptable)

---

## Strictness Rules (These CAUSE FAIL)

### 1. Completeness (Strict)
- If asked for "all departments" and reference shows 10, agent must show all 10
- If asked for "top 5" and reference shows 5, agent must show exactly 5
- Showing fewer items than requested = **FAIL**

### 2. Factual Accuracy (Strict)
- Entity names must match: "John Smith" ≠ "John" (unless reference uses "John")
- Numerical values must be accurate (within rounding tolerance)
- Relationships must be correct: "Department A has 5 issues" - both dept and count must match

### 3. Completeness of Information (Strict)
- If reference includes department AND count, agent must include both
- Missing any requested field = **FAIL**
- Example: Reference shows "Finance: 10 issues", agent shows "Finance" only = **FAIL**

### 4. No Hallucination (Strict)
- Agent must not include information not present in reference
- Agent must not make up values or entities
- If reference shows 3 departments, agent showing 4 = **FAIL** (unless asked for all)

---

## Special Cases

### "Show all" or "List all" Queries
- Agent must show all items from reference (or clearly indicate more exist)
- If reference has 10 items, showing only 3 without noting "showing 3 of 10" = **FAIL**

### Count/Aggregation Queries
- Exact numbers must match
- "How many departments?" - if reference says 10, agent must say 10
- Saying "several" or "multiple" when exact count is needed = **FAIL**

### Comparison Queries
- "Which has more?" - Agent must identify correct winner
- "Department A has more than B" - if reference says opposite = **FAIL**

---

## Response Format

You must respond in exactly this format:

 - Verdict: PASS or FAIL
 - Explanation: [Concise reasoning explaining why]

---

Now evaluate the agent's response above.
"""

    # Invoke the LLM judge
    response = llm.invoke([HumanMessage(content=judge_prompt)])
    judge_output = response.content
    return judge_output



# ===== Notebook cell 97 =====
import pandas as pd

def run_evaluation_suite(test_cases_df: pd.DataFrame, text2sql_agent, verbose: bool = False) -> pd.DataFrame:
    """
    Run evaluation suite on test cases and return results DataFrame.

    Args:
        test_cases_df: DataFrame with 'query' and 'reference_answer' columns
        text2sql_agent: Compiled LangGraph agent
        verbose: Whether to show detailed agent execution

    Returns:
        DataFrame with evaluation results including PASS/FAIL verdicts
    """
    evaluation_results = []

    print("="*100)
    print(f"STARTING EVALUATION SUITE - {len(test_cases_df)} Test Cases")
    print("="*100)

    for index, row in test_cases_df.iterrows():
        query = row['query']
        reference_answer = row['reference_answer']

        print(f"\n{'─'*100}")
        print(f"TEST CASE {index + 1}/{len(test_cases_df)}")
        print(f"{'─'*100}")
        print(f"Query: {query}")
        print(f"{'─'*100}")

        # Execute query with the text2sql agent
        print("\n🤖 Running Agent...")
        response = call_text2sql_agent(
            agent=text2sql_agent,
            query=query,
            verbose=verbose
        )
        agent_response = response[-1].text

        print(f"\n📊 Agent Response:")
        print(agent_response)

        print(f"\n📋 Reference Answer:")
        print(reference_answer)

        # Evaluate the agent's response
        print(f"\nEvaluating...")
        judge_output = evaluate_response(query, agent_response, reference_answer)
        print("⚖️ Judge's Evaluation:\n", judge_output)


        # Store results
        evaluation_results.append({
            "query": query,
            "agent_response": agent_response,
            "reference_answer": reference_answer,
            "judge_evaluation": judge_output
        })

    print('='*100)
    print("EVALUATION COMPLETE")
    print("="*100)

    # Create results DataFrame
    results_df = pd.DataFrame(evaluation_results)

    return results_df



# ===== Notebook cell 98 =====
# Run evaluation
results = run_evaluation_suite(
    test_cases_df=test_cases_df,
    text2sql_agent=text2sql_agent,
    verbose=False
)



# ===== Notebook cell 99 =====
print(results)
