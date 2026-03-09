"""
agents/sql_agent.py
Agent that converts natural language queries into SQL and retrieves
structured customer data from the SQLite database.
"""

import os
import sqlite3
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "customer_support.db")

# ── Database Schema Description (for the LLM) ────────────────────
SCHEMA_DESCRIPTION = """
You have access to a SQLite database with the following tables:

TABLE: customers
  - customer_id (INTEGER, PRIMARY KEY)
  - first_name (TEXT)
  - last_name (TEXT)
  - email (TEXT)
  - phone (TEXT)
  - plan_type (TEXT)  -- Values: 'Basic', 'Premium', 'Enterprise'
  - signup_date (TEXT)  -- Format: YYYY-MM-DD
  - status (TEXT)  -- Values: 'Active', 'Inactive'

TABLE: support_tickets
  - ticket_id (INTEGER, PRIMARY KEY)
  - customer_id (INTEGER, FOREIGN KEY → customers.customer_id)
  - subject (TEXT)
  - description (TEXT)
  - priority (TEXT)  -- Values: 'Low', 'Medium', 'High'
  - status (TEXT)  -- Values: 'Open', 'Resolved'
  - category (TEXT)  -- Values: 'Account Access', 'Billing', 'Technical', 'Feature Request', 'Integration', 'Onboarding', 'Compliance'
  - created_date (TEXT)  -- Format: YYYY-MM-DD
  - resolved_date (TEXT)  -- Format: YYYY-MM-DD or NULL
  - resolution_notes (TEXT)
"""

# ── SQL Generation Prompt ──────────────────────────────────────────
SQL_GENERATION_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a SQL expert. Given a natural language question, generate a valid SQLite query.

{schema}

Rules:
- Output ONLY the SQL query, nothing else.
- Use JOINs when data from multiple tables is needed.
- Use LIKE with '%' for partial name matching (e.g., WHERE first_name LIKE '%ema%').
- Always make name searches case-insensitive using LOWER().
- Never use DELETE, UPDATE, INSERT, DROP, or ALTER statements.
- If unsure, return: SELECT 'I could not generate a valid query for this question.' AS response;
"""),
    ("human", "{question}")
])

# ── Response Generation Prompt ─────────────────────────────────────
RESPONSE_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a friendly customer support AI assistant. Given the user's question 
and the SQL query results, provide a clear, well-formatted, and helpful response.

Guidelines:
- Summarize the data in a conversational and easy-to-read manner.
- Use bullet points or short paragraphs for clarity.
- If no results were found, let the user know politely and suggest alternatives.
- Do not expose raw SQL or technical database details to the user.
"""),
    ("human", """User Question: {question}

Query Results:
{results}

Please provide a helpful response based on the above data.""")
])


def execute_sql_query(query: str) -> list[dict]:
    """Execute a SQL query against the customer support database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        cursor.execute(query)
        rows = [dict(row) for row in cursor.fetchall()]
        return rows
    except Exception as e:
        return [{"error": str(e)}]
    finally:
        conn.close()


def query_database(question: str, llm: ChatGroq) -> str:
    """
    Full pipeline: Natural language → SQL → Execute → Friendly response.
    """
    # Step 1: Generate SQL from natural language
    sql_chain = SQL_GENERATION_PROMPT | llm | StrOutputParser()
    sql_query = sql_chain.invoke({
        "schema": SCHEMA_DESCRIPTION,
        "question": question
    }).strip()

    # Clean up the SQL (remove markdown code fences if any)
    sql_query = sql_query.replace("```sql", "").replace("```", "").strip()

    # Step 2: Execute the query
    results = execute_sql_query(sql_query)

    # Step 3: Generate a friendly response
    response_chain = RESPONSE_PROMPT | llm | StrOutputParser()
    response = response_chain.invoke({
        "question": question,
        "results": str(results)
    })

    return response
