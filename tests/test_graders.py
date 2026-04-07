from models import SupportTicketAction
from server.grader import grade_task
from server.support_ops_environment import SupportOpsEnvironment


def test_easy_task_can_reach_full_score() -> None:
    env = SupportOpsEnvironment()
    env.reset(task_id="easy_password_reset")
    env.step(SupportTicketAction(operation="view_ticket", ticket_id="ACC-101"))
    env.step(SupportTicketAction(operation="set_priority", ticket_id="ACC-101", value="low"))
    env.step(SupportTicketAction(operation="assign_team", ticket_id="ACC-101", value="account_access"))
    env.step(SupportTicketAction(operation="add_tag", ticket_id="ACC-101", value="password_reset"))
    env.step(
        SupportTicketAction(
            operation="draft_reply",
            ticket_id="ACC-101",
            text="We sent a reset email and secure recovery steps for your account.",
        )
    )
    env.step(SupportTicketAction(operation="resolve_ticket", ticket_id="ACC-101"))
    result = grade_task(env._runtime)
    assert result["score"] == 1.0


def test_wrong_distractor_actions_reduce_score() -> None:
    env = SupportOpsEnvironment()
    env.reset(task_id="hard_account_takeover")
    env.step(SupportTicketAction(operation="view_ticket", ticket_id="BIL-101"))
    env.step(SupportTicketAction(operation="set_priority", ticket_id="BIL-101", value="low"))
    result = grade_task(env._runtime)
    assert 0.0 <= result["score"] < 0.1
