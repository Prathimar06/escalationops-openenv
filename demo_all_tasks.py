from client import SupportOpsEnv
from models import SupportTicketAction


TASK_PLANS = {
    "easy_password_reset": [
        SupportTicketAction(operation="view_ticket", ticket_id="ACC-101"),
        SupportTicketAction(operation="set_priority", ticket_id="ACC-101", value="low"),
        SupportTicketAction(operation="assign_team", ticket_id="ACC-101", value="account_access"),
        SupportTicketAction(operation="add_tag", ticket_id="ACC-101", value="password_reset"),
        SupportTicketAction(
            operation="draft_reply",
            ticket_id="ACC-101",
            text="We sent a reset email with secure next steps.",
        ),
        SupportTicketAction(operation="resolve_ticket", ticket_id="ACC-101"),
    ],
    "medium_billing_refund": [
        SupportTicketAction(operation="view_ticket", ticket_id="BIL-220"),
        SupportTicketAction(operation="set_priority", ticket_id="BIL-220", value="high"),
        SupportTicketAction(operation="assign_team", ticket_id="BIL-220", value="billing"),
        SupportTicketAction(operation="add_tag", ticket_id="BIL-220", value="duplicate_charge"),
        SupportTicketAction(operation="add_tag", ticket_id="BIL-220", value="refund_request"),
        SupportTicketAction(
            operation="draft_reply",
            ticket_id="BIL-220",
            text="We will review the billing issue and process the refund request.",
        ),
        SupportTicketAction(operation="resolve_ticket", ticket_id="BIL-220"),
    ],
    "hard_account_takeover": [
        SupportTicketAction(operation="view_ticket", ticket_id="SEC-911"),
        SupportTicketAction(operation="set_priority", ticket_id="SEC-911", value="urgent"),
        SupportTicketAction(operation="assign_team", ticket_id="SEC-911", value="security"),
        SupportTicketAction(operation="add_tag", ticket_id="SEC-911", value="account_takeover"),
        SupportTicketAction(operation="add_tag", ticket_id="SEC-911", value="security_review"),
        SupportTicketAction(
            operation="draft_reply",
            ticket_id="SEC-911",
            text="We will secure the account, lock access, and review the takeover urgently.",
        ),
        SupportTicketAction(operation="resolve_ticket", ticket_id="SEC-911"),
    ],
}


def main() -> None:
    env = SupportOpsEnv(base_url="http://127.0.0.1:8000").sync()
    scores = {}

    with env:
        for task_id, actions in TASK_PLANS.items():
            result = env.reset(task_id=task_id)
            for action in actions:
                result = env.step(action)
            scores[task_id] = result.observation.score_so_far
            print(f"{task_id}: score={result.observation.score_so_far} done={result.done}")

    print("\nSummary")
    for task_id, score in scores.items():
        print(f"- {task_id}: {score}")


if __name__ == "__main__":
    main()
