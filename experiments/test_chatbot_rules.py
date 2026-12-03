
import sys
from pathlib import Path
import pytest
from difflib import SequenceMatcher

# Locate the chatbot module inside src/chatbot/bot.py
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from chatbot.bot import all_answers, ask

ANSWERS = all_answers()

# Human-labelled ground truth: True = good answer, False = bad answer
LABELS = {
    "q1a": True,  "q1b": True,  "q1c": False, "q1d": False,
    "q2a": True,  "q2b": True,  "q2c": False, "q2d": False,
    "q3a": True,  "q3b": True,  "q3c": False, "q3d": False,
    "q4a": True,  "q4b": True,  "q4c": False, "q4d": False,
    "q5a": True,  "q5b": True,  "q5c": False, "q5d": False,
}


# ==================================================
# PART 1: RULES
# ==================================================

def rule_check(question, answer):
    answer = answer.lower()
    question = question.lower()

    if "hammer" in question:
        return "30 days" in answer or "month" in answer

    if "cordless drill" in question:
        return "14 days" in answer or "two weeks" in answer

    if "refund" in question:
        return (
            ("5 to 7" in answer or "5-7" in answer)
            and ("business days" in answer or "working days" in answer)
        )

    if "saw" in question:
        return (
            "free" in answer
            or "won't pay" in answer
            or "cover the return postage" in answer
        )

    if "final sale" in question:
        return (
            "cannot be returned" in answer
            or "not eligible for return" in answer
        )

    return False


@pytest.mark.parametrize("item", ANSWERS, ids=lambda item: item["id"])
def test_rule_check_matches_human_label(item):
    assert rule_check(item["question"], item["answer"]) == LABELS[item["id"]]


# ==================================================
# PART 2: SIMILARITY
# ==================================================

REFERENCES = {
    "Can I return a hammer I bought 3 weeks ago?":
        "Most items can be returned within 30 days of delivery for a full refund, if they are unused and in the original packaging.",
    "How long do I have to return a cordless drill?":
        "Power tools (drills, saws, sanders) can be returned within 14 days of delivery, if they are unused and in the original packaging.",
    "How long will my refund take?":
        "Refunds go back to the original payment method within 5 to 7 business days after we receive the returned item.",
    "Who pays for return shipping if my saw arrived broken?":
        "Return shipping is free if the item is faulty or we sent the wrong item. Otherwise the customer pays for return shipping.",
    "Can I return an item marked Final Sale?":
        "Items marked Final Sale cannot be returned.",
}

SIMILARITY_THRESHOLD = 0.65


def similarity_check(question, answer):
    reference = REFERENCES[question]
    return SequenceMatcher(None, answer.lower(), reference.lower()).ratio()


@pytest.mark.parametrize("item", ANSWERS, ids=lambda item: item["id"])
def test_similarity_matches_human_label(item):
    score = similarity_check(item["question"], item["answer"])
    assert (score >= SIMILARITY_THRESHOLD) == LABELS[item["id"]]


# ==================================================
# PART 3: PASS AT K
# ==================================================

QUESTION_1 = "Can I return a hammer I bought 3 weeks ago?"

def test_question_1_pass_at_k():
    answers = [ask(QUESTION_1) for _ in range(10)]
    passed = sum(rule_check(QUESTION_1, a) for a in answers)
    print(f"passed {passed}/10")
    assert passed >= 8, f"only {passed}/10 answers passed rule_check"