from src.predict import predict_category

team_map = {
    "network": "Network Ops Team",
    "hardware": "Hardware Support",
    "software": "Software Engineering",
    "access": "Access Management",
}


def auto_assign_ticket(description):
    category = predict_category(description)
    assigned_team = team_map.get(category, "General IT")
    return category, assigned_team


if __name__ == "__main__":
    desc = "Outlook not opening after update"
    category, team = auto_assign_ticket(desc)
    print("Category:", category)
    print("Assigned To:", team)
