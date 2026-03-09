# 🤖 GenAI Multi-Agent Customer Support System

A **Generative AI-powered Multi-Agent System** built with **LangChain**, **LangGraph**, and **Groq** that enables natural language interaction with both structured customer data (SQL) and unstructured policy documents (RAG).

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│                  Streamlit UI                    │
│          (Chat Interface + PDF Upload)           │
└──────────────────────┬──────────────────────────┘
                       │
               ┌───────▼───────┐
               │  LangGraph    │
               │ Orchestrator  │
               │  (Router)     │
               └───────┬───────┘
                       │
            ┌──────────┼──────────┐
            │                     │
    ┌───────▼───────┐    ┌───────▼───────┐
    │   SQL Agent   │    │   RAG Agent   │
    │               │    │               │
    │ NL → SQL →    │    │ PDF → Chunks  │
    │ Execute →     │    │ → FAISS →     │
    │ Respond       │    │ Retrieve →    │
    │               │    │ Respond       │
    └───────┬───────┘    └───────┬───────┘
            │                     │
    ┌───────▼───────┐    ┌───────▼───────┐
    │    SQLite     │    │  FAISS Vector │
    │   Database    │    │     Store     │
    └───────────────┘    └───────────────┘

    ┌─────────────────────────────────────┐
    │           MCP Server                │
    │  (Exposes agents as MCP tools)      │
    └─────────────────────────────────────┘
```

## ✨ Features

- **SQL Agent**: Converts natural language queries into SQL to retrieve customer profiles, support ticket history, billing info, and more from a structured database.
- **RAG Agent**: Processes uploaded PDF policy documents, creates vector embeddings, and answers questions with context-aware responses.
- **LangGraph Orchestrator**: Intelligently routes user queries to the correct agent using intent classification.
- **MCP Server**: Exposes agent capabilities via the Model Context Protocol for external integration.
- **Streamlit Chat UI**: User-friendly chat interface with PDF upload, agent badges, and conversation history.

## 🛠️ Technology Stack

| Component | Technology |
|-----------|-----------|
| LLM | Groq (LLaMA 3.3 70B) |
| Orchestration | LangGraph |
| Agents | LangChain |
| Embeddings | HuggingFace (all-MiniLM-L6-v2) |
| Vector DB | FAISS |
| SQL DB | SQLite |
| Server | MCP (Model Context Protocol) |
| UI | Streamlit |

## 📁 Project Structure

```
tcs-genai-multiagent/
├── agents/
│   ├── __init__.py
│   ├── sql_agent.py          # SQL query agent
│   ├── rag_agent.py          # RAG document agent
│   └── orchestrator.py       # LangGraph multi-agent router
├── data/
│   └── customer_support.db   # SQLite database (auto-generated)
├── documents/                 # PDF upload directory
├── faiss_index/              # FAISS vector index (auto-generated)
├── app.py                    # Streamlit UI
├── mcp_server.py             # MCP Server
├── setup_database.py         # Database initialization script
├── requirements.txt          # Python dependencies
├── .env                      # Environment variables
└── README.md                 # This file
```

## 🚀 Setup & Installation

### Prerequisites
- Python 3.10 or higher
- Groq API key (free at [console.groq.com](https://console.groq.com))

### Step 1: Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/tcs-genai-multiagent.git
cd tcs-genai-multiagent
```

### Step 2: Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment
```bash
# Edit .env and add your Groq API key
echo "GROQ_API_KEY=your_actual_groq_key" > .env
```

### Step 5: Initialize the Database
```bash
python setup_database.py
```

### Step 6: Run the Application
```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`.

## 📖 Usage

### Querying Customer Data (SQL Agent)
Ask natural language questions about customers and support tickets:
- *"Give me a quick overview of customer Ema's profile and past support ticket details."*
- *"Show all high priority tickets that are still open."*
- *"How many customers are on the Enterprise plan?"*
- *"What is Carlos Rivera's email and account status?"*

### Querying Policy Documents (RAG Agent)
1. Upload a company policy PDF using the sidebar.
2. Ask questions about the uploaded documents:
   - *"What is the current refund policy?"*
   - *"How do I cancel my subscription?"*
   - *"What are the support hours?"*

### MCP Server
To run the MCP server for external integration:
```bash
python mcp_server.py
```

## 🧪 Sample Data

The database comes pre-loaded with:
- **10 customers** with profiles (name, email, phone, plan type, status)
- **15 support tickets** across categories: Billing, Technical, Account Access, Feature Request, Integration, Onboarding, Compliance

## 📹 Demo Video

[Demo Video Link](https://drive.google.com/file/d/1PT_yrzfQMzA3if4wmBi629UHuVHGI9qU/view?usp=drive_link)

## 👤 Author

**Ayush Patel**  
Master of Applied Computer Science — Concordia University  
📧 aayushhpatel04@gmail.com  
🔗 [LinkedIn](https://www.linkedin.com/in/ayushpatel04) | [GitHub](https://github.com/Ayushhpatel04)
