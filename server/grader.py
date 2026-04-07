from __future__ import annotations

from typing import Any


TASK_WEIGHTS = {
    "easy_password_reset": {
        "priority": 0.15,
        "team": 0.2,
        "tags": 0.15,
        "reply": 0.25,
        "resolve": 0.25,
    },
    "medium_billing_refund": {
        "priority": 0.15,
        "team": 0.15,
        "tags": 0.2,
        "reply": 0.25,
        "resolve": 0.25,
    },
    "hard_account_takeover": {
        "view_first": 0.1,
        "priority": 0.15,
        "team": 0.15,
        "tags": 0.2,
        "reply": 0.2,
        "resolve": 0.2,
    },
}


def _normalize_text(value: str | None) -> str:
    return (value or "").strip().lower()


def _target_ticket(runtime_state: dict[str, Any]) -> dict[str, Any]:
    for ticket in runtime_state["tickets"].values():
        if ticket["ground_truth"].get("target"):
            return ticket
    raise RuntimeError("Task has no target ticket.")


def _completed_requirements(runtime_state: dict[str, Any]) -> list[str]:
    task_id = runtime_state["task"]["id"]
    weights = TASK_WEIGHTS[task_id]
    ticket = _target_ticket(runtime_state)
    truth = ticket["ground_truth"]
    completed: list[str] = []

    if weights.get("view_first"):
        if runtime_state["viewed_ticket_ids"] and runtime_state["viewed_ticket_ids"][0] == ticket["ticket_id"]:
            completed.append("view_first")

    if _normalize_text(ticket.get("priority")) == truth.get("priority"):
        completed.append("priority")
    if _normalize_text(ticket.get("assigned_team")) == truth.get("team"):
        completed.append("team")

    required_tags = set(truth.get("tags", []))
    actual_tags = {tag.strip().lower() for tag in ticket.get("tags", [])}
    if required_tags and required_tags.issubset(actual_tags):
        completed.append("tags")

    reply_text = _normalize_text(ticket.get("draft_reply"))
    reply_keywords = truth.get("reply_keywords", [])
    if reply_text and all(keyword in reply_text for keyword in reply_keywords):
        completed.append("reply")

    if truth.get("resolve") and bool(ticket.get("resolved")):
        completed.append("resolve")

    return completed


def compute_score(runtime_state: dict[str, Any]) -> float:
    task_id = runtime_state["task"]["id"]
    weights = TASK_WEIGHTS[task_id]
    completed = set(_completed_requirements(runtime_state))
    score = sum(weight for key, weight in weights.items() if key in completed)

    target_ticket = _target_ticket(runtime_state)
    target_id = target_ticket["ticket_id"]
    bad_touch_penalty = 0.0
    for action in runtime_state["action_records"]:
        ticket_id = action.get("ticket_id")
        if not ticket_id or ticket_id == target_id:
            continue
        if action["operation"] != "view_ticket":
            bad_touch_penalty += 0.05

    score -= min(bad_touch_penalty, 0.2)
    return round(max(0.0, min(1.0, score)), 4)


def grade_task(runtime_state: dict[str, Any]) -> dict[str, Any]:
    completed = _completed_requirements(runtime_state)
    return {
        "task_id": runtime_state["task"]["id"],
        "score": compute_score(runtime_state),
        "completed_requirements": completed,
    }
