from dotenv import load_dotenv
import os

from crewai import Crew
from agents.researcher import research_agent
from tasks.research_task import create_research_task
from tools.save_report import save_report

load_dotenv()

# Use local Ollama by default. Override with MODEL_NAME or OLLAMA_HOST in .env if needed.
model_name = os.getenv("MODEL_NAME", "ollama/qwen2.5:3b")

topic = input("Enter research topic:")

task = create_research_task(research_agent, topic)

crew = Crew(agents=[research_agent], tasks=[task], chat_llm=model_name, verbose=True)

result = crew.kickoff()

path = save_report(topic, result)

print("\nReport Saved:")
print(path)
