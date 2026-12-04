# AI-Powered Business Intelligence Agent

An end-to-end business intelligence application that combines
interactive data visualization, natural-language analytics,
LLM function calling, and automated business reporting.

Built with Python, DuckDB, Google Gemini, LangGraph,
Streamlit, and Plotly.

## Project Overview

Traditional BI dashboards require users to manually explore
filters and visualizations to answer business questions.

This project develops an AI-powered analytics assistant that
allows users to ask questions in natural language, automatically
execute predefined SQL analytics tools, and generate
data-grounded business insights.

The application analyzes the UCI Online Retail dataset,
containing over 540,000 transaction records.

## Application Demo

### Interactive Sales Dashboard

![Sales Dashboard](docs/screenshots/dashboard.png)

### AI Analytics Assistant

![AI Analytics Assistant](docs/screenshots/ai_assistant.png)

### AI Business Reports

![AI Business Report](docs/screenshots/ai_report.png)


## Key Features

### 1. Interactive BI Dashboard

- Sales performance KPIs
- Monthly revenue trends
- Country-level sales rankings
- Interactive date and country filters
- CSV export

### 2. AI Analytics Assistant

- Natural-language business questions
- Gemini function calling
- Automated selection of Python analytics tools
- Read-only DuckDB queries
- Multi-tool execution
- Tool execution logs

### 3. LangGraph Agent Workflow

The agent uses a state-based workflow to coordinate
LLM reasoning, analytics tool execution, and final responses.

Features include:

- Explicit tool calling
- Conditional routing
- Tool argument validation
- Bounded execution rounds
- Structured execution logs

### 4. AI Business Reporting

- Country-level sales comparisons
- Automated KPI summaries
- AI-generated management insights
- Monthly performance tables
- Markdown report export

### 5. Testing and Evaluation

- 31 automated local tests passed
- 15 analytics and SQL tests
- 9 LangGraph workflow tests
- 7 business reporting tests
- 5 live LLM evaluation scenarios completed

Live evaluation checks expected tool calls, selected numerical
values, and handling of unsupported business questions.

These evaluations do not establish perfect LLM accuracy.

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[Streamlit Web Application]

    B --> C[Interactive Dashboard]
    B --> D[AI Analytics Assistant]
    B --> E[Business Report Generator]

    C --> F[SQL Analytics Tools]
    D --> G[LangGraph Agent]
    E --> G

    G --> H[Google Gemini API]
    H --> G
    G --> I[Tool Execution Node]
    I --> F

    F --> J[DuckDB Database]
    J --> F

    G --> K[Business Insights]
    K --> B
```

## Technology Stack

| Component           | Technology        |
| ------------------- | ----------------- |
| Programming         | Python            |
| Data Processing     | pandas            |
| Database            | DuckDB            |
| Visualization       | Streamlit, Plotly |
| LLM                 | Google Gemini     |
| Agent Orchestration | LangGraph         |
| Testing             | pytest            |
| Version Control     | Git, GitHub       |

## Dataset

**Source:** UCI Machine Learning Repository —
Online Retail Dataset.

Dataset URL:
https://archive.ics.uci.edu/dataset/352/online+retail

The dataset contains retail transactions from
December 2010 to December 2011.

### Data Processing

The preprocessing pipeline classifies transactions into:

- SALE
- RETURN
- ZERO_PRICE
- BAD_DEBT_ADJUSTMENT

The project retains transaction-level records and applies
consistent business definitions for financial metrics.

### Business KPI Definitions

- Gross Sales: Total SALE transaction amounts.
- Returns: Total RETURN transaction amounts.
- Net Sales: Gross Sales + Returns.
- Sales Orders: Distinct SALE invoice numbers.
- Unique Customers: Distinct non-null customer IDs
  associated with SALE transactions.

Bad debt adjustments are excluded from net sales.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/AI-BI-Agent.git
cd AI-BI-Agent
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Gemini API

Copy `.env.example` to `.env`.

Add your Gemini API key:

```dotenv
GEMINI_API_KEY=your_api_key_here
```

Never commit your real API key.

### 5. Prepare the dataset

Download `Online Retail.xlsx` from the UCI repository.

Place the file in:

```text
data/Online Retail.xlsx
```

Run the preprocessing pipeline:

```bash
python clean_data.py
python build_database.py
```

### 6. Launch the application

```bash
python -m streamlit run app.py
```

Open:

http://localhost:8501

## Example Questions

- What are the net sales in Germany?
- Which three countries generated the highest revenue?
- How did monthly sales change in Germany?
- Compare Germany and France's sales performance.
- Can the company's profit margin be calculated?

## Testing

Run all local tests:

```bash
python -m pytest tests/ -q
```

Latest verified local result:

```text
31 passed
```

Run the live Agent evaluation:

```bash
python evaluate_agent.py
```

Live evaluations require Gemini API access and may consume
API quota.

## Limitations

- The dataset is historical, not real-time.
- The first and last months are incomplete.
- Missing customer IDs affect customer counts.
- Duplicate transaction rows are retained.
- The system uses predefined SQL analytics tools rather
  than unrestricted text-to-SQL generation.
- The AI assistant does not automatically inherit
  Dashboard filter selections.
- Chat history is displayed in the UI, but follow-up
  questions are processed independently.
- LLM-generated insights may contain errors and should
  be reviewed before business decisions.
- Gemini API availability and free-tier quotas may vary.

## Future Improvements

- Multi-turn conversational memory
- Additional analytics tools
- Automated numerical consistency checks
- PDF report export
- More comprehensive LLM evaluation
- Cloud deployment

## Project Purpose

This project demonstrates the integration of traditional
business intelligence workflows with modern AI Agent
capabilities, including tool calling, workflow orchestration,
data-grounded responses, and automated reporting.
