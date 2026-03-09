"""
agents/orchestrator.py
LangGraph-based multi-agent orchestrator that routes user queries
to the appropriate agent (SQL or RAG) based on intent classification.
"""

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from agents.sql_agent import query_database
from agents.rag_agent import query_documents


# ── State Definition ───────────────────────────────────────────────
class AgentState(TypedDict):
    question: str
    agent_type: str
    response: str


# ── Intent Classification Prompt ──────────────────────────────────
CLASSIFIER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a query classifier for a customer support system. 
Classify the user's query into exactly one of two categories:

1. "sql" — if the question is about specific customer data, profiles, support tickets, 
   account details, billing history, ticket status, or any structured/database information.
   Examples: "Show me Ema's profile", "What tickets does Carlos have?", 
   "How many active customers?", "List all high priority tickets"

2. "rag" — if the question is about company policies, procedures, guidelines, 
   refund policies, terms of service, or any information from documents/PDFs.
   Examples: "What is the refund policy?", "How do I cancel my subscription?",
   "What are the support hours?", "Explain the privacy policy"

Respond with ONLY "sql" or "rag", nothing else."""),
    ("human", "{question}")
])


def create_orchestrator(llm: ChatGroq):
    """Build and return the LangGraph multi-agent orchestrator."""

    # ── Node: Classify Intent ──────────────────────────────────────
    def classify_intent(state: AgentState) -> AgentState:
        chain = CLASSIFIER_PROMPT | llm | StrOutputParser()
        result = chain.invoke({"question": state["question"]}).strip().lower()

        # Default to RAG if classification is unclear
        agent_type = "sql" if "sql" in result else "rag"
        return {**state, "agent_type": agent_type}

    # ── Node: SQL Agent ────────────────────────────────────────────
    def sql_agent_node(state: AgentState) -> AgentState:
        response = query_database(state["question"], llm)
        return {**state, "response": response}

    # ── Node: RAG Agent ────────────────────────────────────────────
    def rag_agent_node(state: AgentState) -> AgentState:
        response = query_documents(state["question"], llm)
        return {**state, "response": response}

    # ── Router: Direct to Correct Agent ────────────────────────────
    def route_to_agent(state: AgentState) -> Literal["sql_agent", "rag_agent"]:
        return "sql_agent" if state["agent_type"] == "sql" else "rag_agent"

    # ── Build the Graph ────────────────────────────────────────────
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("classifier", classify_intent)
    workflow.add_node("sql_agent", sql_agent_node)
    workflow.add_node("rag_agent", rag_agent_node)

    # Set entry point
    workflow.set_entry_point("classifier")

    # Add conditional routing from classifier
    workflow.add_conditional_edges(
        "classifier",
        route_to_agent,
        {
            "sql_agent": "sql_agent",
            "rag_agent": "rag_agent",
        }
    )

    # Both agents go to END
    workflow.add_edge("sql_agent", END)
    workflow.add_edge("rag_agent", END)

    # Compile and return
    return workflow.compile()
