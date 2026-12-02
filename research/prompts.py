"""Frozen candidate prompt templates and reproducible paired schedules."""
from hashlib import sha256
from itertools import product
import random

CONDITIONS = ("raw", "persona", "length_matched", "structured")
VERSION = "1"
PERSONA = "You are an expert professional.\n\n"
STRUCTURE = (
    "Role: Work as an expert professional.\n"
    "Context: Use the task and available materials as the source of context.\n"
    "Constraints: Follow the stated requirements and respect the available inputs.\n"
    "Steps: Identify the requested work, inspect relevant inputs, produce the deliverables, "
    "and verify them against the task description.\n"
    "Output format: Use the names, formats, and locations specified in the original task.\n\n"
)
FILLER = (" The following section is part of this message. "
          "This introductory text is included before the original passage.") 


def render(original, condition, encode=None):
    if not original.strip():
        raise ValueError("An original task prompt is required")
    if condition == "raw":
        return original
    if condition == "persona":
        return PERSONA + original
    if condition == "structured":
        return STRUCTURE + original
    if condition != "length_matched":
        raise ValueError(f"Unknown condition: {condition}")
    if encode is None:
        raise ValueError("Length matching requires the frozen generation model tokenizer")
    target = len(encode(STRUCTURE + original))
    words = (FILLER * 12).split()
    candidates = (" ".join(words[:n]) + "\n\n" + original for n in range(1, len(words) + 1))
    return min(candidates, key=lambda prompt: abs(len(encode(prompt)) - target))


def schedule(task_ids, trials=3, seed=42):
    task_ids = sorted(set(task_ids))
    rows = list(product(task_ids, CONDITIONS, range(1, trials + 1)))
    random.Random(seed).shuffle(rows)
    return rows


def digest(prompt):
    return sha256(prompt.encode("utf-8")).hexdigest()
