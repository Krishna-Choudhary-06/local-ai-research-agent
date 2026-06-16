# AI & Automation Research Agent

AI & Automation Research Agent that continuously researches AI trends, agent frameworks, automation platforms, and emerging technologies, generating actionable intelligence reports and distributing them through n8n-powered workflows.

## Features

- Deep topic research
- Structured report generation
- Markdown report storage
- Local execution
- Telegram integration (planned)
- Email integration (planned)
- WhatsApp integration (planned)
- Future multi-agent architecture

## Tech Stack

- Python 3.11
- CrewAI
- Gemini
- n8n
- SQLite
- Git

## Project Structure

```text
research-agent/

├── agents/
├── tasks/
├── prompts/
├── tools/
├── integrations/
├── schemas/
├── reports/
├── knowledge/
├── logs/
├── database/
├── config/
├── workflows/
├── docs/
├── tests/

├── main.py
├── requirements.txt
├── .env
└── .gitignore
```

## Setup

### Clone

```bash
git clone https://github.com/YOUR_USERNAME/research-agent.git

cd research-agent
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate

Windows:

```bash
venv\Scripts\activate
```

Linux/Mac:

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment

Create `.env`

```env
GEMINI_API_KEY=your_api_key
```

### Run

```bash
python main.py
```

## Roadmap

### Phase 1
- Single Research Agent
- Report Generation
- Local Storage

### Phase 2
- Telegram Integration
- Email Delivery

### Phase 3
- WhatsApp Delivery
- Scheduled Research

### Phase 4
- Knowledge Base
- Memory

### Phase 5
- Multi-Agent Research Team
- RAG