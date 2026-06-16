from crewai import Task

def create_research_task(agent, topic):

    return Task(
        description=f"""
        Conduct deep research on:

        {topic}

        Requirements:

        1. Explain the topic clearly.
        2. Identify latest developments.
        3. Analyze trends.
        4. Highlight opportunities.
        5. Highlight risks.
        6. Provide recommendations.
        7. Include useful sources.

        Use structured sections.
        """,

        expected_output="""
        Professional research report containing:

        - Executive Summary
        - Key Findings
        - Analysis
        - Opportunities
        - Risks
        - Recommendations
        - Sources
        """,

        agent=agent
    )