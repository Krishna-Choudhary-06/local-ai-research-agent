from pydantic import BaseModel

class ResearchReport(BaseModel):
    title: str
    summary: str
    key_findings: list[str]
    opportunities: list[str]
    risks: list[str]
    recommendations: list[str]
    sources: list[str]