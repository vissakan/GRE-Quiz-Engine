# 🎯 GRE Adaptive Diagnostic Engine

> A 1-Dimension Adaptive Testing system that dynamically adjusts question difficulty in real time using **Item Response Theory (IRT)** — and generates a personalized AI study plan at the end using **Groq (Llama 3.3 70B)**.

---

## 📸 Preview

```
Welcome Screen → Adaptive Quiz (10 questions) → Score + AI Study Plan
```

- Questions get harder when you answer correctly, easier when you don't
- Live ability score updates after every answer
- Correct answers highlighted in green, wrong in red — with animations
- AI-generated 3-step study plan targeting your specific weak topics

---

## 🏗️ Tech Stack

| Layer       | Technology                              |
|-------------|-----------------------------------------|
| Backend     | Python 3.11 + FastAPI                   |
| Database    | MongoDB Atlas (async via Motor)         |
| AI          | Groq API — Llama 3.3 70B (free)        |
| Algorithm   | 2-Parameter IRT (Item Response Theory)  |
| Frontend    | Vanilla HTML/CSS/JS (single file)       |
| Environment | python-dotenv                           |

---

## 📁 Project Structure

```
adaptive-gre-engine/
│
├── app/
│   ├── main.py                   ← FastAPI app entry point + CORS
│   ├── core/
│   │   └── database.py           ← MongoDB Atlas connection (Motor)
│   ├── models/
│   │   ├── question.py           ← Question schema (Pydantic)
│   │   └── session.py            ← UserSession schema (Pydantic)
│   ├── routes/
│   │   └── session.py            ← All 4 REST API endpoints
│   └── services/
│       ├── adaptive.py           ← IRT algorithm (core logic)
│       ├── session_service.py    ← DB operations + question selection
│       └── ai_service.py        ← Groq LLM study plan generation
│
├── scripts/
│   └── seed_questions.py         ← Seeds 20 GRE questions into MongoDB
│
├── tests/
│   └── test_adaptive.py          ← Unit tests for IRT algorithm
│
├── frontend/
│   └── index.html                ← Full quiz UI (served by FastAPI)
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup & Installation

### Prerequisites
- Python 3.11+
- MongoDB Atlas account (free tier)
- Groq API key (free at [console.groq.com](https://console.groq.com))

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/adaptive-gre-engine.git
cd adaptive-gre-engine
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and fill in your values:

```env
MONGO_URI=mongodb+srv://<username>:<password>@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
DB_NAME=gre_adaptive
GROQ_API_KEY=gsk_your_key_here
```

### 4. Seed the database

```bash
python scripts/seed_questions.py
```

Expected output:
```
🗑️  Cleared existing questions.
✅ Seeded 20 questions into 'gre_adaptive.questions'
   [Algebra              ] difficulty: 0.1
   [Geometry             ] difficulty: 0.15
   ...
```

### 5. Start the server

```bash
uvicorn app.main:app --reload
```

### 6. Open the app

```
http://localhost:8000
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`  | `/` | Serves the quiz frontend |
| `POST` | `/api/session/start` | Start a new quiz session |
| `GET`  | `/api/next-question?session_id=...` | Get next adaptive question |
| `POST` | `/api/submit-answer` | Submit answer, get IRT update |
| `GET`  | `/api/study-plan?session_id=...` | Get AI study plan (after 10 Qs) |

Interactive API docs: `http://localhost:8000/docs`

### Example: Start a session

```bash
curl -X POST http://localhost:8000/api/session/start
```

```json
{
  "session_id": "a3f9c2d1-...",
  "ability_score": 0.5,
  "message": "Session started. Answer 10 questions to get your study plan!"
}
```

### Example: Submit an answer

```bash
curl -X POST http://localhost:8000/api/submit-answer \
  -H "Content-Type: application/json" \
  -d '{"session_id": "a3f9c2d1-...", "question_id": "...", "selected_answer": "B"}'
```

```json
{
  "is_correct": true,
  "correct_answer": "B",
  "new_ability_score": 0.6231,
  "questions_answered": 3,
  "test_complete": false
}
```

---

## 🧠 Adaptive Algorithm — How It Works

### Starting Point
Every student begins with `ability_score = 0.5` (mid-range on a 0.1–1.0 scale).

### Question Selection
A MongoDB aggregation pipeline finds the **unanswered question whose difficulty is closest to the student's current ability score**.

```python
pipeline = [
    {"$match": {"_id": {"$nin": answered_ids}}},
    {"$addFields": {
        "diff_from_ability": {"$abs": {"$subtract": ["$difficulty", ability]}}
    }},
    {"$sort": {"diff_from_ability": 1}},
    {"$limit": 1}
]
```

### Ability Update (2PL IRT Model)

```
P(correct) = 1 / (1 + e^(−1.7 × a × (θ − b)))
```

Where:
- `θ` = student's current ability score
- `b` = question difficulty (0.1 to 1.0)
- `a` = question discrimination parameter

**Ability update rule:**
```
Correct:   θ_new = θ + 0.3 × (1 − P)
Incorrect: θ_new = θ − 0.3 × P
```

**Effect in practice:**

| Scenario | Result |
|----------|--------|
| Hard question answered correctly | Large ability boost |
| Easy question answered correctly | Small ability boost |
| Hard question answered incorrectly | Small ability drop |
| Easy question answered incorrectly | Large ability drop |

### Test Completion
After **10 questions**, the session is marked `completed` and the AI study plan becomes available.

---

## 🤖 AI Study Plan

Once the test is complete, the student's performance data is sent to **Groq (Llama 3.3 70B)**:

- Final ability score
- Overall accuracy percentage
- Per-topic breakdown (e.g. Algebra: 2/3 correct)
- Topics struggled with

The model returns a structured **3-step personalized study plan** with concrete actions and time estimates targeting the student's weak areas.

---

## 🧪 Running Tests

```bash
pytest tests/
```

Tests cover:
- IRT probability at equal ability/difficulty ≈ 0.5
- Ability increases on correct, decreases on incorrect
- Ability clamped at min (0.1) and max (1.0)
- Larger boost for harder correct answers
- Test completion at exactly 10 questions

---

## 📝 AI Log — How AI Tools Were Used

**What AI helped with:**
- Generating and calibrating 20 GRE-style questions with difficulty scores from 0.1–1.0
- Writing the initial IRT probability and ability update functions
- Structuring the MongoDB aggregation pipeline for nearest-difficulty question lookup
- Drafting the Groq prompt to produce structured, actionable 3-step output

**What required manual work and judgment:**
- Tuning `LEARNING_RATE = 0.3` — too high caused ability scores to oscillate wildly; required testing with simulated answer sequences
- Fixing SSL certificate verification errors on macOS + Anaconda (`httpx.Client(verify=False)`)
- Deciding the `discrimination` parameter range (0.8–1.6) to ensure harder questions meaningfully separate ability levels
- Caching the study plan in MongoDB to avoid duplicate LLM calls on page refresh

---

## 📄 License

MIT — free to use, modify, and distribute.
