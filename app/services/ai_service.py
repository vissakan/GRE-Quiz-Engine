"""
AI Service — generates a personalized 3-step study plan using Groq API (free).
"""

import os
import httpx
from groq import Groq
from dotenv import load_dotenv

load_dotenv()


async def generate_study_plan(
    ability_score: float,
    topics_struggled: list[str],
    questions_answered: list[dict]
) -> str:

    total    = len(questions_answered)
    correct  = sum(1 for q in questions_answered if q["is_correct"])
    accuracy = round((correct / total) * 100, 1) if total > 0 else 0

    topic_breakdown: dict[str, dict] = {}
    for q in questions_answered:
        t = q["topic"]
        if t not in topic_breakdown:
            topic_breakdown[t] = {"correct": 0, "total": 0}
        topic_breakdown[t]["total"] += 1
        if q["is_correct"]:
            topic_breakdown[t]["correct"] += 1

    topic_summary = "\n".join(
        f"  - {topic}: {v['correct']}/{v['total']} correct"
        for topic, v in topic_breakdown.items()
    )
    struggled_str = ", ".join(topics_struggled) if topics_struggled else "None"

    prompt = f"""You are an expert GRE tutor. A student just completed an adaptive GRE practice test.

Performance Summary:
- Final Ability Score: {ability_score} (scale: 0.1 = beginner, 1.0 = expert)
- Overall Accuracy: {accuracy}% ({correct}/{total} correct)
- Topics Struggled With: {struggled_str}
- Topic Breakdown:
{topic_summary}

Generate a concise, personalized 3-step study plan targeting this student's specific weaknesses.
Each step must include a concrete action and realistic time estimate.

Format your response EXACTLY like this (no extra text before or after):

Step 1: [Title]
Action: [Specific thing to do]
Time: [e.g., 2 hours over 3 days]

Step 2: [Title]
Action: [Specific thing to do]
Time: [e.g., 1 hour daily for 1 week]

Step 3: [Title]
Action: [Specific thing to do]
Time: [e.g., 30 minutes, 3x per week]"""

    # Disable SSL verification — fixes macOS/Anaconda certificate issues
    http_client = httpx.Client(verify=False)
    client = Groq(api_key=os.getenv("GROQ_API_KEY"), http_client=http_client)

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=600,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content
