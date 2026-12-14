# ResearchPilot AI – Multi-Agent Autonomous Research Assistant

ResearchPilot AI is an AI-powered research assistant designed to automate research workflows using multiple specialized AI agents. It helps users gather information, process research queries, and generate structured responses through an interactive Streamlit interface.

blob:https://chatgpt.com/3be4555b-d2cd-46f4-b2cf-139c6f5821f3

## Features

- **Multi-Agent Architecture:** Uses specialized AI agents to handle different research tasks.
- **AI-Powered Research:** Processes user queries using large language models.
- **Tool Integration:** Connects external tools for information retrieval and research.
- **Agent Orchestration:** Uses LangChain and LangGraph to coordinate agent workflows.
- **Interactive Interface:** Provides a user-friendly interface built with Streamlit.
- **Automated Research Workflow:** Combines agent execution and information processing.

## Tech Stack

- Python
- LangChain
- LangGraph
- Groq API
- Streamlit
- Tavily Search API

## Project Structure

```text
multi-agent/
│
├── agents.py
├── app.py
├── pipeline.py
├── tools.py
├── style.css
├── requirements.txt
├── .gitignore
└── .streamlit/
    └── config.toml
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/VASUJAIN2004/ResearchPilot-AI-Multi-Agent-Autonomous-Research-Assistant.git
```

### 2. Navigate to the project directory

```bash
cd ResearchPilot-AI-Multi-Agent-Autonomous-Research-Assistant
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment (Windows)

```powershell
.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
uv pip install -r requirements.txt
```

### 6. Configure API keys

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Use the exact environment variable names required by your code. Never commit API keys to GitHub.

### 7. Run the application

```bash
streamlit run app.py
```

## Deployment

The application is intended for deployment using Streamlit Community Cloud.

# LIVE DEMO
https://researchpilot-ai-multi-agent-autonomous-research-assistant-dgt.streamlit.app/

## Author
VASU JAIN


