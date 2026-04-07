from client import SupportOpsEnv
from models import SupportTicketAction


def show_result(label: str, result) -> None:
    print(f"\n=== {label} ===")
    print("message:", result.observation.message)
    print("score_so_far:", result.observation.score_so_far)
    print("reward:", result.reward)
    print("done:", result.done)
    print("selected_ticket_id:", result.observation.selected_ticket_id)
    if result.observation.selected_ticket_details:
        print(result.observation.selected_ticket_details)


def main() -> None:
    env = SupportOpsEnv(base_url="http://127.0.0.1:8000").sync()
    actions = [
        ("view", SupportTicketAction(operation="view_ticket", ticket_id="ACC-101")),
        (
            "priority",
            SupportTicketAction(operation="set_priority", ticket_id="ACC-101", value="low"),
        ),
        (
            "team",
            SupportTicketAction(
                operation="assign_team", ticket_id="ACC-101", value="account_access"
            ),
        ),
        (
            "tag",
            SupportTicketAction(operation="add_tag", ticket_id="ACC-101", value="password_reset"),
        ),
        (
            "reply",
            SupportTicketAction(
                operation="draft_reply",
                ticket_id="ACC-101",
                text="We sent a reset email with secure next steps.",
            ),
        ),
        ("resolve", SupportTicketAction(operation="resolve_ticket", ticket_id="ACC-101")),
    ]

    with env:
        result = env.reset(task_id="easy_password_reset")
        show_result("reset", result)

        for label, action in actions:
            result = env.step(action)
            show_result(label, result)


if __name__ == "__main__":
    main()
