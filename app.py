from src.auto_assign import auto_assign_ticket

print("----- IT Ticket Automation System -----")

while True:
    text = input("\nEnter ticket description (or 'exit'): ")

    if text.lower() == "exit":
        break

    category, team = auto_assign_ticket(text)
    print("Predicted Category:", category)
    print("Assigned Team:", team)
