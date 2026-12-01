"""Prepare a reproducible pilot sample for independent human verification."""
from hashlib import sha256
from pathlib import Path
from random import Random
import shutil


def prepare_review(records, directory, tasks, all_completed=False):
    public, private = [], {}
    for benchmark in ("job-bench", "aa-briefcase-lite"):
        candidates = sorted((row for row in records if row["benchmark"] == benchmark),
                            key=lambda row: (row["task_id"], row["condition"], row["trial"]))
        Random(f"42/{benchmark}/human-review").shuffle(candidates)
        if all_completed:
            selected = [row for row in candidates if row["completion"]]
        else:
            selected = candidates if benchmark == "aa-briefcase-lite" else candidates[:1]
        task, evaluation, _ = tasks[benchmark]
        criteria = [item for item in evaluation.criteria if item.get("scoring_type") != "pairwise"]
        for row in selected:
            trial_key = f"{benchmark}/{row['condition']}/{row['trial']}"
            sample_id = sha256(("pilot-review/42/" + trial_key).encode()).hexdigest()[:12]
            target = directory / "human-review" / sample_id
            target.mkdir(parents=True, exist_ok=True)
            for filename in sorted(row["artifacts"]):
                shutil.copyfile(directory / Path(trial_key) / "artifacts" / filename, target / filename)
            public.append({"review_id": sample_id, "original_task": task.prompt,
                           "required_deliverables": task.outputs, "criteria": criteria,
                           "provided_deliverables": sorted(row["artifacts"]),
                           "review_instructions": (
                               "Open the complete submission. Record file completion and an independently "
                               "evidenced pass/fail per criterion. For spreadsheets, inspect formulas, tabs "
                               "and rendered layout and record where recalculation affects the verdict."
                           )})
            private[sample_id] = {"trial": trial_key, "model_outcomes": row["outcomes"]}
    (directory / "human-review").mkdir(exist_ok=True)
    return public, private
