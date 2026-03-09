"""
mcp_server.py
Model Context Protocol (MCP) server that exposes the multi-agent
system's capabilities as tools for external integration.
"""

import os
import sys
import json
import asyncio
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from langchain_groq import ChatGroq

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

from agents.sql_agent import query_database
from agents.rag_agent import query_documents, process_pdf

load_dotenv()

# ── Initialize MCP Server ─────────────────────────────────────────
mcp = FastMCP(
    "Customer Support AI",
    description="Multi-Agent system for customer support with SQL and document queries"
)

# ── Initialize LLM ────────────────────────────────────────────────
llm = ChatGroq(
    model_name="llama-3.3-70b-versatile",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)


# ── MCP Tools ──────────────────────────────────────────────────────
@mcp.tool()
def query_customer_data(question: str) -> str:
    """Query structured customer data using natural language.
    Use this for questions about customer profiles, support tickets,
    billing, account status, and any database-stored information.

    Args:
        question: Natural language question about customer data
    """
    return query_database(question, llm)


@mcp.tool()
def query_policy_documents(question: str) -> str:
    """Query company policy documents using natural language.
    Use this for questions about refund policies, terms of service,
    support procedures, and any information from uploaded PDFs.

    Args:
        question: Natural language question about company policies
    """
    return query_documents(question, llm)


@mcp.tool()
def upload_document(file_path: str) -> str:
    """Process and index a PDF document for searching.

    Args:
        file_path: Path to the PDF file to process
    """
    if not os.path.exists(file_path):
        return f"Error: File not found at {file_path}"
    try:
        num_chunks = process_pdf(file_path)
        return f"Successfully processed document: {num_chunks} chunks indexed."
    except Exception as e:
        return f"Error processing document: {str(e)}"


# ── Run Server ─────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Starting MCP Server for Customer Support AI...")
    mcp.run(transport="stdio")
