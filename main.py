from dataclasses import dataclass
from collections import Counter

SEVERITY_WEIGHT = {"critical": 40, "high": 25, "medium": 12, "low": 5}

@dataclass
class ToolIncident:
    ticket_id: str
    hub: str
    category: str
    severity: str
    users_affected: int
    age_hours: int
    workaround: bool

    @property
    def priority_score(self):
        score = SEVERITY_WEIGHT[self.severity] + min(self.users_affected, 30)
        score += min(self.age_hours // 12, 10)
        if not self.workaround:
            score += 15
        return score

    @property
    def response_target_hours(self):
        return {"critical": 4, "high": 12, "medium": 48, "low": 120}[self.severity]

    @property
    def breached(self):
        return self.age_hours > self.response_target_hours

def triage_queue(incidents):
    ranked = sorted(incidents, key=lambda item: item.priority_score, reverse=True)
    return [{
        "ticket_id": item.ticket_id,
        "hub": item.hub,
        "category": item.category,
        "severity": item.severity,
        "priority_score": item.priority_score,
        "breached": item.breached,
        "next_step": "Escalate in Jira and update hub in Slack" if item.breached else "Assign owner in Jira",
    } for item in ranked]

def recurring_themes(incidents, minimum=2):
    counts = Counter(item.category for item in incidents)
    return {category: count for category, count in counts.most_common() if count >= minimum}

def sample_incidents():
    return [
        ToolIncident("INC-001", "Paris", "scanner_sync", "critical", 24, 6, False),
        ToolIncident("INC-002", "London", "photo_upload", "high", 12, 20, True),
        ToolIncident("INC-003", "Milan", "scanner_sync", "medium", 8, 30, True),
        ToolIncident("INC-004", "Singapore", "label_printing", "low", 3, 10, True),
        ToolIncident("INC-005", "Hong Kong", "photo_upload", "medium", 9, 60, False),
    ]

def main():
    incidents = sample_incidents()
    print("Ranked triage queue:")
    for row in triage_queue(incidents):
        print(row)
    print("Recurring themes:", recurring_themes(incidents))

if __name__ == "__main__":
    main()
