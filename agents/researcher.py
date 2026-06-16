from dotenv import load_dotenv
import os
from crewai import Agent, LLM

load_dotenv()

# Resolve model from .env — defaults to local Ollama qwen2.5:3b
model_name = os.getenv("MODEL_NAME", "ollama/qwen2.5:3b")
ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")

# Read system prompt for backstory
_prompt_path = os.path.join(os.path.dirname(__file__), "..", "prompts", "system_prompt.md")
try:
    with open(_prompt_path, "r", encoding="utf-8") as f:
        _system_prompt = f.read()
except FileNotFoundError:
    _system_prompt = "You are a Senior AI & Automation Research Analyst."

# Build LLM pointing at local Ollama
llm = LLM(
    model=model_name,
    base_url=f"{ollama_host}/v1",
    api_key="ollama",   # Ollama requires a non-empty dummy key
)

research_agent = Agent(
    role="Senior AI & Automation Research Analyst",

    goal="""
    Continuously research AI, AI Agents, Automation, n8n, CrewAI, LLMs, RAG,
    Agentic Systems, AI Startups, AI Products, and emerging technologies.
    Transform raw information into actionable intelligence, trends, opportunities,
    and implementation recommendations.
    """,

    backstory=_system_prompt,

    llm=llm,

    verbose=True,

    allow_delegation=False,
)