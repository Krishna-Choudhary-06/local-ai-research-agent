from pathlib import Path
from datetime import datetime

def save_report(topic, content):

    safe_name = topic.lower().replace(" ", "_")

    filename = f"{datetime.now().strftime('%Y-%m-%d')}_{safe_name}.md"

    report_path = Path("reports") / filename

    report_path.write_text(
        str(content),
        encoding="utf-8"
    )

    return report_path