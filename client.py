from openenv.core.client_types import StepResult
from openenv.core.env_client import EnvClient

try:
    from .models import SupportOpsState, SupportTicketAction, SupportTicketObservation
except ImportError:
    from models import SupportOpsState, SupportTicketAction, SupportTicketObservation


class SupportOpsEnv(EnvClient[SupportTicketAction, SupportTicketObservation, SupportOpsState]):
    def _step_payload(self, action: SupportTicketAction) -> dict:
        return action.model_dump(exclude_none=True)

    def _parse_result(self, payload: dict) -> StepResult[SupportTicketObservation]:
        observation = SupportTicketObservation.model_validate(payload.get("observation", {}))
        observation.reward = payload.get("reward")
        observation.done = bool(payload.get("done", False))
        observation.metadata = payload.get("metadata", {})
        return StepResult(
            observation=observation,
            reward=float(payload.get("reward", 0.0)) if payload.get("reward") is not None else None,
            done=bool(payload.get("done", False)),
        )

    def _parse_state(self, payload: dict) -> SupportOpsState:
        return SupportOpsState.model_validate(payload)
