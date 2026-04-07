from __future__ import annotations

from copy import deepcopy
from typing import Any
from uuid import uuid4

from openenv.core.env_server.interfaces import Environment

from models import SupportOpsState, SupportTicketAction, SupportTicketObservation

from .grader import grade_task
from .tasks import get_task_definition, list_task_ids


class SupportOpsEnvironment(Environment):
    def __init__(self) -> None:
        self._runtime: dict[str, Any] = {}
        self._state = SupportOpsState(
            episode_id=str(uuid4()),
            step_count=0,
            task_id="",
            task_title="",
            difficulty="easy",
            selected_ticket_id=None,
            viewed_ticket_ids=[],
            completed_requirements=[],
            action_history=[],
            mistakes=[],
            score_so_far=0.0,
            step_budget=0,
            remaining_steps=0,
        )

    def reset(
        self,
        seed: int | None = None,
        episode_id: str | None = None,
        task_id: str | None = None,
        **_: Any,
    ) -> SupportTicketObservation:
        task_key = task_id or list_task_ids()[0]
        task = get_task_definition(task_key)
        tickets = {}
        for ticket in task["tickets"]:
            tickets[ticket["ticket_id"]] = {
                **deepcopy(ticket),
                "priority": None,
                "assigned_team": None,
                "tags": [],
                "draft_reply": None,
                "resolved": False,
            }

        self._runtime = {
            "task": task,
            "tickets": tickets,
            "selected_ticket_id": None,
            "viewed_ticket_ids": [],
            "action_records": [],
            "mistakes": [],
            "done": False,
        }
        self._state = SupportOpsState(
            episode_id=episode_id or str(uuid4()),
            step_count=0 if seed is None else 0,
            task_id=task["id"],
            task_title=task["title"],
            difficulty=task["difficulty"],
            selected_ticket_id=None,
            viewed_ticket_ids=[],
            completed_requirements=[],
            action_history=[],
            mistakes=[],
            score_so_far=0.0,
            step_budget=task["step_budget"],
            remaining_steps=task["step_budget"],
        )
        observation = self._build_observation("Episode reset. Review the inbox and start triaging.")
        observation.reward = 0.0
        observation.done = False
        observation.metadata = {"task_id": task["id"]}
        return observation

    def step(self, action: SupportTicketAction, **_: Any) -> SupportTicketObservation:
        if self._runtime.get("done"):
            observation = self._build_observation("Episode is already complete. Reset to start again.")
            observation.reward = 0.0
            observation.done = True
            observation.metadata = {"final_score": self._state.score_so_far}
            return observation

        before_score = self._state.score_so_far
        message = self._apply_action(action)
        self._state.step_count += 1
        self._state.remaining_steps = max(0, self._state.step_budget - self._state.step_count)

        grader_result = grade_task(self._runtime)
        self._state.completed_requirements = grader_result["completed_requirements"]
        self._state.score_so_far = grader_result["score"]

        reward = round(self._state.score_so_far - before_score, 4)
        if message.startswith("Invalid"):
            reward -= 0.05
        if "Wrong ticket" in message or "distractor" in message.lower():
            reward -= 0.1

        done = False
        if action.operation == "finish":
            done = True
            reward += 0.1 if self._state.score_so_far >= 0.95 else -0.05
        elif self._state.remaining_steps == 0:
            done = True
            message += " Step budget exhausted."
            reward -= 0.05
        elif self._state.score_so_far >= 1.0:
            done = True
            reward += 0.1
            message += " All rubric items satisfied."

        self._runtime["done"] = done
        observation = self._build_observation(message)
        observation.reward = round(reward, 4)
        observation.done = done
        observation.metadata = {
            "task_id": self._state.task_id,
            "completed_requirements": self._state.completed_requirements,
            "final_score": self._state.score_so_far if done else None,
        }
        return observation

    @property
    def state(self) -> SupportOpsState:
        return self._state

    @property
    def runtime(self) -> dict[str, Any]:
        return self._runtime

    def _apply_action(self, action: SupportTicketAction) -> str:
        record = {
            "operation": action.operation,
            "ticket_id": action.ticket_id,
            "value": action.value,
            "text": action.text,
        }
        self._runtime["action_records"].append(record)
        self._state.action_history.append(
            f"{action.operation}:{action.ticket_id or '-'}:{(action.value or action.text or '').strip()[:48]}"
        )

        if action.operation == "finish":
            return "Agent chose to finish the episode."

        if not action.ticket_id:
            self._runtime["mistakes"].append("Missing ticket_id.")
            self._state.mistakes.append("Missing ticket_id.")
            return "Invalid action: ticket_id is required."

        ticket = self._runtime["tickets"].get(action.ticket_id)
        if not ticket:
            self._runtime["mistakes"].append(f"Unknown ticket {action.ticket_id}.")
            self._state.mistakes.append(f"Unknown ticket {action.ticket_id}.")
            return f"Invalid action: unknown ticket_id {action.ticket_id}."

        target = bool(ticket["ground_truth"].get("target"))
        if not target and action.operation != "view_ticket":
            self._runtime["mistakes"].append(f"Touched distractor ticket {action.ticket_id}.")
            self._state.mistakes.append(f"Touched distractor ticket {action.ticket_id}.")

        if action.operation == "view_ticket":
            self._runtime["selected_ticket_id"] = ticket["ticket_id"]
            self._state.selected_ticket_id = ticket["ticket_id"]
            if ticket["ticket_id"] not in self._runtime["viewed_ticket_ids"]:
                self._runtime["viewed_ticket_ids"].append(ticket["ticket_id"])
            self._state.viewed_ticket_ids = list(self._runtime["viewed_ticket_ids"])
            return f"Opened ticket {ticket['ticket_id']}."

        if self._state.selected_ticket_id != ticket["ticket_id"]:
            return f"Invalid action: view ticket {ticket['ticket_id']} before editing it."

        if action.operation == "set_priority":
            if not action.value:
                return "Invalid action: set_priority requires value."
            ticket["priority"] = action.value.strip().lower()
            return f"Priority set to {ticket['priority']} for {ticket['ticket_id']}."

        if action.operation == "assign_team":
            if not action.value:
                return "Invalid action: assign_team requires value."
            ticket["assigned_team"] = action.value.strip().lower()
            return f"Assigned {ticket['ticket_id']} to {ticket['assigned_team']}."

        if action.operation == "add_tag":
            if not action.value:
                return "Invalid action: add_tag requires value."
            tag = action.value.strip().lower()
            if tag not in ticket["tags"]:
                ticket["tags"].append(tag)
                return f"Added tag {tag} to {ticket['ticket_id']}."
            return f"Tag {tag} already exists on {ticket['ticket_id']}."

        if action.operation == "draft_reply":
            if not action.text:
                return "Invalid action: draft_reply requires text."
            ticket["draft_reply"] = action.text.strip().lower()
            return f"Drafted reply for {ticket['ticket_id']}."

        if action.operation == "resolve_ticket":
            ticket["resolved"] = True
            if not target:
                return f"Wrong ticket resolved: {ticket['ticket_id']} is a distractor ticket."
            return f"Resolved ticket {ticket['ticket_id']}."

        return f"Invalid action: unsupported operation {action.operation}."

    def _build_observation(self, message: str) -> SupportTicketObservation:
        selected_ticket_id = self._state.selected_ticket_id
        selected_details = None
        if selected_ticket_id:
            ticket = self._runtime["tickets"][selected_ticket_id]
            selected_details = (
                f"Ticket {ticket['ticket_id']}\n"
                f"Subject: {ticket['subject']}\n"
                f"Customer: {ticket['customer']}\n"
                f"Summary: {ticket['summary']}\n"
                f"Body: {ticket['body']}\n"
                f"Current priority: {ticket['priority']}\n"
                f"Assigned team: {ticket['assigned_team']}\n"
                f"Tags: {ticket['tags']}\n"
                f"Reply drafted: {bool(ticket['draft_reply'])}\n"
                f"Resolved: {ticket['resolved']}"
            )

        inbox_summary = []
        for ticket in self._runtime["tickets"].values():
            inbox_summary.append(
                f"{ticket['ticket_id']} | {ticket['subject']} | {ticket['summary']}"
            )

        return SupportTicketObservation(
            task_id=self._state.task_id,
            difficulty=self._state.difficulty,
            instructions=self._runtime["task"]["instructions"],
            inbox_summary=inbox_summary,
            selected_ticket_id=selected_ticket_id,
            selected_ticket_details=selected_details,
            completed_requirements=list(self._state.completed_requirements),
            message=message,
            action_history=list(self._state.action_history),
            remaining_steps=self._state.remaining_steps,
            score_so_far=self._state.score_so_far,
        )
