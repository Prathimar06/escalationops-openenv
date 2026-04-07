from typing import Literal

from pydantic import Field
from openenv.core.env_server.types import Action, Observation, State


class SupportTicketAction(Action):
    operation: Literal[
        "view_ticket",
        "set_priority",
        "assign_team",
        "add_tag",
        "draft_reply",
        "resolve_ticket",
        "finish",
    ] = Field(..., description="Atomic support-operations action to execute.")
    ticket_id: str | None = Field(
        default=None,
        description="Ticket identifier to operate on. Required for every operation except finish.",
    )
    value: str | None = Field(
        default=None,
        description="Scalar value for the action, such as a priority, team name, or resolution label.",
    )
    text: str | None = Field(
        default=None,
        description="Free-form text payload used for reply drafts.",
    )


class SupportTicketObservation(Observation):
    task_id: str = Field(..., description="Current task identifier.")
    difficulty: Literal["easy", "medium", "hard"] = Field(..., description="Task difficulty.")
    instructions: str = Field(..., description="Goal the agent should solve for this episode.")
    inbox_summary: list[str] = Field(
        ..., description="Visible queue summary for all tickets in the current inbox."
    )
    selected_ticket_id: str | None = Field(
        default=None, description="Ticket currently opened by the agent."
    )
    selected_ticket_details: str | None = Field(
        default=None, description="Full details for the selected ticket when one is open."
    )
    completed_requirements: list[str] = Field(
        default_factory=list, description="Rubric items that are currently satisfied."
    )
    message: str = Field(..., description="Environment feedback after the last action.")
    action_history: list[str] = Field(
        default_factory=list, description="Compact history of actions taken so far."
    )
    remaining_steps: int = Field(..., description="How many actions remain before truncation.")
    score_so_far: float = Field(
        ..., description="Current deterministic grader score in the range [0.0, 1.0]."
    )


class SupportOpsState(State):
    task_id: str = Field(..., description="Current task identifier.")
    task_title: str = Field(..., description="Human-readable title for the task.")
    difficulty: Literal["easy", "medium", "hard"] = Field(..., description="Task difficulty.")
    selected_ticket_id: str | None = Field(default=None, description="Currently open ticket.")
    viewed_ticket_ids: list[str] = Field(
        default_factory=list, description="Tickets the agent has opened."
    )
    completed_requirements: list[str] = Field(
        default_factory=list, description="Rubric items currently satisfied."
    )
    action_history: list[str] = Field(
        default_factory=list, description="All actions taken this episode."
    )
    mistakes: list[str] = Field(
        default_factory=list, description="Incorrect or low-quality actions observed so far."
    )
    score_so_far: float = Field(..., description="Current normalized grader score.")
    step_budget: int = Field(..., description="Maximum steps allowed in the episode.")
    remaining_steps: int = Field(..., description="Remaining actions before truncation.")
