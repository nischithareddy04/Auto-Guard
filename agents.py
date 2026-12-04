from datetime import date, timedelta

def run_agent(agent_name, subscriptions):
    today = date.today()
    active = [s for s in subscriptions if s.get("status") == "Active"]
    if agent_name == "monitor":
        upcoming = []
        for s in active:
            try:
                due = date.fromisoformat(s["next_payment"])
                days = (due - today).days
                if 0 <= days <= 7:
                    upcoming.append(f"{s['name']} is due in {days} day(s) on {due.isoformat()} (Rs {s['amount']:.2f}).")
                elif days < 0:
                    upcoming.append(f"{s['name']} has a past due date ({due.isoformat()}). Check its status.")
            except Exception:
                pass
        return "Subscription Monitoring Agent\n" + ("\n".join(upcoming) if upcoming else "No active subscription payments are due in the next 7 days.")
    if agent_name == "spending":
        total = sum(float(s["amount"]) for s in active)
        categories = {}
        for s in active:
            categories[s.get("category", "Other")] = categories.get(s.get("category", "Other"), 0) + float(s["amount"])
        breakdown = "\n".join(f"- {k}: Rs {v:.2f}" for k, v in sorted(categories.items(), key=lambda x: -x[1]))
        return (f"Spending Analysis Agent\nTotal of listed active subscription amounts: Rs {total:.2f}.\n"
                "Category breakdown:\n" + (breakdown or "No category data yet.") +
                "\nNote: totals mix billing cycles; compare monthly costs only after normalizing cycles.")
    if agent_name == "recommend":
        if not active:
            return "Financial Recommendation Agent\nAdd your subscriptions first. Then I can identify recurring costs to review."
        highest = max(active, key=lambda s: float(s["amount"]))
        return (f"Financial Recommendation Agent\nYour highest listed active subscription is {highest['name']} "
                f"(Rs {float(highest['amount']):.2f} per {highest['billing_cycle'].lower()}). "
                "Review whether you use it regularly, compare its plan with cheaper options, "
                "and check the renewal date before deciding. This is general budgeting guidance, not financial advice.")
    return "Agent not found."
