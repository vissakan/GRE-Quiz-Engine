"""
Adaptive Algorithm — 2-Parameter IRT (Item Response Theory)

IRT Formula:
  P(correct) = 1 / (1 + e^(-1.7 * a * (theta - b)))

  theta = student ability score (0.1 to 1.0)
  b     = question difficulty  (0.1 to 1.0)
  a     = question discrimination parameter

Ability Update after each answer:
  Correct:   theta += 0.3 * (1 - P)   → big boost if question was hard
  Incorrect: theta -= 0.3 * P         → big drop if question was easy
"""

import math

LEARNING_RATE = 0.3
MIN_ABILITY   = 0.1
MAX_ABILITY   = 1.0
MAX_QUESTIONS = 10


def probability_correct(ability: float, difficulty: float, discrimination: float = 1.0) -> float:
    """Probability a student of given ability answers this question correctly."""
    exponent = -1.7 * discrimination * (ability - difficulty)
    return 1.0 / (1.0 + math.exp(exponent))


def update_ability(current_ability: float, difficulty: float, discrimination: float, is_correct: bool) -> float:
    """Return new ability score after one answered question."""
    p = probability_correct(current_ability, difficulty, discrimination)
    delta = LEARNING_RATE * (1.0 - p) if is_correct else -LEARNING_RATE * p
    return round(max(MIN_ABILITY, min(MAX_ABILITY, current_ability + delta)), 4)


def is_test_complete(questions_answered_count: int) -> bool:
    """Test ends after MAX_QUESTIONS answers."""
    return questions_answered_count >= MAX_QUESTIONS
