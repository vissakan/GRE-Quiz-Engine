"""
Seed script: Inserts 20 GRE-style questions into MongoDB Atlas.
Run with: python scripts/seed_questions.py
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME", "gre_adaptive")

# ─────────────────────────────────────────────
# 20 GRE-style questions (10 Math + 10 Verbal)
# difficulty: 0.1 (easiest) → 1.0 (hardest)
# discrimination: IRT 'a' parameter (how well
#   the question separates ability levels)
# ─────────────────────────────────────────────

QUESTIONS = [

    # ─── MATH ───────────────────────────────

    {
        "question_text": "If 2x + 5 = 13, what is the value of x?",
        "options": {"A": "3", "B": "4", "C": "5", "D": "6"},
        "correct_answer": "B",
        "difficulty": 0.1,
        "discrimination": 0.8,
        "topic": "Algebra",
        "tags": ["linear equations", "GRE Math", "beginner"]
    },
    {
        "question_text": "A rectangle has a length of 8 and a width of 5. What is its area?",
        "options": {"A": "26", "B": "40", "C": "13", "D": "80"},
        "correct_answer": "B",
        "difficulty": 0.15,
        "discrimination": 0.8,
        "topic": "Geometry",
        "tags": ["area", "rectangle", "GRE Math", "beginner"]
    },
    {
        "question_text": "What is 15% of 200?",
        "options": {"A": "25", "B": "30", "C": "35", "D": "40"},
        "correct_answer": "B",
        "difficulty": 0.2,
        "discrimination": 0.9,
        "topic": "Arithmetic",
        "tags": ["percentage", "GRE Math"]
    },
    {
        "question_text": "If a train travels 120 miles in 2 hours, what is its average speed in miles per hour?",
        "options": {"A": "50", "B": "55", "C": "60", "D": "65"},
        "correct_answer": "C",
        "difficulty": 0.3,
        "discrimination": 1.0,
        "topic": "Arithmetic",
        "tags": ["speed", "distance", "rate", "GRE Math"]
    },
    {
        "question_text": "What is the value of x² - 5x + 6 when x = 3?",
        "options": {"A": "0", "B": "3", "C": "6", "D": "-6"},
        "correct_answer": "A",
        "difficulty": 0.4,
        "discrimination": 1.1,
        "topic": "Algebra",
        "tags": ["quadratic", "substitution", "GRE Math"]
    },
    {
        "question_text": "In a class of 40 students, 60% passed a test. How many students failed?",
        "options": {"A": "14", "B": "16", "C": "18", "D": "24"},
        "correct_answer": "B",
        "difficulty": 0.5,
        "discrimination": 1.2,
        "topic": "Arithmetic",
        "tags": ["percentage", "word problem", "GRE Math"]
    },
    {
        "question_text": "If log₂(x) = 5, what is the value of x?",
        "options": {"A": "10", "B": "25", "C": "32", "D": "64"},
        "correct_answer": "C",
        "difficulty": 0.65,
        "discrimination": 1.3,
        "topic": "Algebra",
        "tags": ["logarithms", "GRE Math", "intermediate"]
    },
    {
        "question_text": "A circle has a circumference of 16π. What is the area of the circle?",
        "options": {"A": "64π", "B": "32π", "C": "16π", "D": "8π"},
        "correct_answer": "A",
        "difficulty": 0.75,
        "discrimination": 1.4,
        "topic": "Geometry",
        "tags": ["circle", "area", "circumference", "GRE Math"]
    },
    {
        "question_text": "If f(x) = 3x² + 2x - 1, what is f(-2)?",
        "options": {"A": "7", "B": "9", "C": "11", "D": "15"},
        "correct_answer": "A",
        "difficulty": 0.85,
        "discrimination": 1.5,
        "topic": "Algebra",
        "tags": ["functions", "substitution", "GRE Math", "advanced"]
    },
    {
        "question_text": "How many integers between 1 and 100 are divisible by both 3 and 5?",
        "options": {"A": "5", "B": "6", "C": "7", "D": "8"},
        "correct_answer": "B",
        "difficulty": 0.95,
        "discrimination": 1.6,
        "topic": "Number Theory",
        "tags": ["divisibility", "LCM", "GRE Math", "hard"]
    },

    # ─── VERBAL ─────────────────────────────

    {
        "question_text": "Choose the word most similar in meaning to BENEVOLENT:",
        "options": {"A": "Hostile", "B": "Charitable", "C": "Indifferent", "D": "Cunning"},
        "correct_answer": "B",
        "difficulty": 0.1,
        "discrimination": 0.8,
        "topic": "Vocabulary",
        "tags": ["synonyms", "GRE Verbal", "beginner"]
    },
    {
        "question_text": "Choose the word most opposite in meaning to LOQUACIOUS:",
        "options": {"A": "Talkative", "B": "Friendly", "C": "Taciturn", "D": "Loud"},
        "correct_answer": "C",
        "difficulty": 0.25,
        "discrimination": 1.0,
        "topic": "Vocabulary",
        "tags": ["antonyms", "GRE Verbal"]
    },
    {
        "question_text": "The professor's lecture was so ______ that many students fell asleep.\nChoose the best word to fill the blank:",
        "options": {"A": "riveting", "B": "provocative", "C": "tedious", "D": "enlightening"},
        "correct_answer": "C",
        "difficulty": 0.3,
        "discrimination": 1.0,
        "topic": "Sentence Completion",
        "tags": ["fill in the blank", "GRE Verbal", "context clues"]
    },
    {
        "question_text": "Choose the word most similar in meaning to EPHEMERAL:",
        "options": {"A": "Permanent", "B": "Transient", "C": "Ancient", "D": "Vibrant"},
        "correct_answer": "B",
        "difficulty": 0.45,
        "discrimination": 1.1,
        "topic": "Vocabulary",
        "tags": ["synonyms", "GRE Verbal", "intermediate"]
    },
    {
        "question_text": "The scientist's findings were considered ______ by her peers because they contradicted decades of established research.\nChoose the best word to fill the blank:",
        "options": {"A": "orthodox", "B": "heretical", "C": "mundane", "D": "redundant"},
        "correct_answer": "B",
        "difficulty": 0.55,
        "discrimination": 1.2,
        "topic": "Sentence Completion",
        "tags": ["fill in the blank", "GRE Verbal", "intermediate"]
    },
    {
        "question_text": "GARRULOUS is to TACITURN as PENURIOUS is to:",
        "options": {"A": "Frugal", "B": "Generous", "C": "Wealthy", "D": "Stingy"},
        "correct_answer": "B",
        "difficulty": 0.65,
        "discrimination": 1.3,
        "topic": "Analogies",
        "tags": ["word relationships", "GRE Verbal", "intermediate"]
    },
    {
        "question_text": "Choose the word most similar in meaning to PROPITIOUS:",
        "options": {"A": "Ominous", "B": "Favorable", "C": "Indecisive", "D": "Rigorous"},
        "correct_answer": "B",
        "difficulty": 0.7,
        "discrimination": 1.3,
        "topic": "Vocabulary",
        "tags": ["synonyms", "GRE Verbal", "advanced"]
    },
    {
        "question_text": "The politician's speech was full of ______ — it sounded impressive but conveyed very little meaning.\nChoose the best word to fill the blank:",
        "options": {"A": "platitudes", "B": "acrimony", "C": "veracity", "D": "candor"},
        "correct_answer": "A",
        "difficulty": 0.8,
        "discrimination": 1.4,
        "topic": "Sentence Completion",
        "tags": ["fill in the blank", "GRE Verbal", "advanced"]
    },
    {
        "question_text": "Choose the word most opposite in meaning to OBSEQUIOUS:",
        "options": {"A": "Servile", "B": "Flattering", "C": "Assertive", "D": "Submissive"},
        "correct_answer": "C",
        "difficulty": 0.88,
        "discrimination": 1.5,
        "topic": "Vocabulary",
        "tags": ["antonyms", "GRE Verbal", "hard"]
    },
    {
        "question_text": "ICONOCLAST is to CONVENTION as MAVERICK is to:\nChoose the best answer:",
        "options": {"A": "Tradition", "B": "Conformity", "C": "Norms", "D": "Orthodoxy"},
        "correct_answer": "C",
        "difficulty": 0.97,
        "discrimination": 1.6,
        "topic": "Analogies",
        "tags": ["word relationships", "GRE Verbal", "hard"]
    },
]


async def seed():
    client = AsyncIOMotorClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db["questions"]

    # Clear existing questions to avoid duplicates on re-run
    await collection.delete_many({})
    print("🗑️  Cleared existing questions.")

    result = await collection.insert_many(QUESTIONS)
    print(f"✅ Seeded {len(result.inserted_ids)} questions into '{DB_NAME}.questions'")

    # Confirm by printing inserted topics
    async for doc in collection.find({}, {"topic": 1, "difficulty": 1, "_id": 0}):
        print(f"   → [{doc['topic']}] difficulty: {doc['difficulty']}")

    client.close()


if __name__ == "__main__":
    asyncio.run(seed())
