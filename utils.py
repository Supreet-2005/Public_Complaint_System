"""
utils.py - AI / NLP helper utilities
Contains:
  • Keyword-based complaint categorizer
  • Priority detector
  • Time-based escalation engine
"""

from datetime import datetime, timezone
from database import update_complaint_priority


# ─────────────────────────────────────────────────────────────
# KEYWORD DICTIONARIES
# ─────────────────────────────────────────────────────────────
CATEGORY_KEYWORDS = {
    "Road": [
        "road", "pothole", "street", "highway", "traffic", "bridge",
        "footpath", "pavement", "accident", "signal", "divider", "construction",
        "blockage", "lane", "speed", "bump",
    ],
    "Water": [
        "water", "pipe", "leak", "supply", "drainage", "sewage",
        "flood", "overflow", "tap", "dirty water", "contamination",
        "borewell", "pump", "canal", "drain",
    ],
    "Electricity": [
        "electricity", "power", "light", "electric", "outage", "blackout",
        "wire", "transformer", "voltage", "current", "pole", "meter",
        "streetlight", "short circuit", "shock",
    ],
}

HIGH_PRIORITY_KEYWORDS = [
    "urgent", "emergency", "immediately", "dangerous", "critical",
    "serious", "accident", "injury", "severe", "hazardous",
    "fire", "shock", "flood",
]

MEDIUM_PRIORITY_KEYWORDS = [
    "important", "soon", "need", "problem", "issue",
    "broken", "damaged", "repair", "fix", "disruption",
]


# ─────────────────────────────────────────────────────────────
# CATEGORIZATION
# ─────────────────────────────────────────────────────────────
def categorize_complaint(text: str) -> str:
    """
    Match complaint text against keyword lists.
    Returns the category with the most keyword hits.
    Falls back to 'General' if no keywords match.
    """
    text_lower = text.lower()
    scores = {cat: 0 for cat in CATEGORY_KEYWORDS}

    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text_lower:
                scores[category] += 1

    best_category = max(scores, key=scores.get)
    return best_category if scores[best_category] > 0 else "General"


# ─────────────────────────────────────────────────────────────
# PRIORITY DETECTION
# ─────────────────────────────────────────────────────────────
def detect_priority(text: str) -> str:
    """
    Scan complaint text for priority signals.
    Returns 'High', 'Medium', or 'Low'.
    """
    text_lower = text.lower()

    for kw in HIGH_PRIORITY_KEYWORDS:
        if kw in text_lower:
            return "High"

    for kw in MEDIUM_PRIORITY_KEYWORDS:
        if kw in text_lower:
            return "Medium"

    return "Low"


# ─────────────────────────────────────────────────────────────
# TIME-BASED ESCALATION ENGINE  (NEW)
# ─────────────────────────────────────────────────────────────
def escalate_complaints(complaints: list) -> list:
    """
    Given a list of complaint rows (sqlite3.Row or dict),
    check age and escalate priority where needed.

    Rules:
      • Age ≥ 2 days & status not Resolved/Closed → upgrade to 'High'
      • Age ≥ 5 days & status not Resolved/Closed → upgrade to 'Urgent'

    Returns the same list with 'priority' values possibly updated in-place
    (also persisted to DB).
    """
    now = datetime.now(timezone.utc)
    result = []

    for row in complaints:
        # Convert Row → mutable dict
        complaint = dict(row)

        status = complaint.get("status", "")
        if status in ("Resolved", "Closed"):
            result.append(complaint)
            continue

        # Parse timestamp (stored as "YYYY-MM-DD HH:MM:SS" by SQLite)
        created_raw = complaint.get("created_at")
        if created_raw:
            try:
                created_dt = datetime.strptime(
                    str(created_raw), "%Y-%m-%d %H:%M:%S"
                ).replace(tzinfo=timezone.utc)
                age_days = (now - created_dt).days
            except ValueError:
                age_days = 0
        else:
            age_days = 0

        current_priority = complaint.get("priority", "Low")
        new_priority = current_priority

        if age_days >= 5 and current_priority != "Urgent":
            new_priority = "Urgent"
        elif age_days >= 2 and current_priority not in ("High", "Urgent"):
            new_priority = "High"

        if new_priority != current_priority:
            update_complaint_priority(complaint["id"], new_priority)
            complaint["priority"] = new_priority
            complaint["_escalated"] = True   # flag for UI badge

        result.append(complaint)

    return result


# ─────────────────────────────────────────────────────────────
# STATUS WORKFLOW HELPERS  (NEW)
# ─────────────────────────────────────────────────────────────
STATUS_FLOW = ["Pending", "In Progress", "Resolved", "Closed"]


def get_next_statuses(current_status: str) -> list:
    """
    Return the list of valid next statuses from the current one.
    'Closed' has no next status (terminal state).
    """
    if current_status not in STATUS_FLOW:
        return STATUS_FLOW
    idx = STATUS_FLOW.index(current_status)
    # Allow moving forward only; Closed = locked
    return STATUS_FLOW[idx + 1:] if idx < len(STATUS_FLOW) - 1 else []


# ─────────────────────────────────────────────────────────────
# DISPLAY HELPERS
# ─────────────────────────────────────────────────────────────
PRIORITY_COLORS = {
    "Low":    "#2ecc71",
    "Medium": "#f39c12",
    "High":   "#e74c3c",
    "Urgent": "#8e44ad",
}

STATUS_COLORS = {
    "Pending":     "#95a5a6",
    "In Progress": "#3498db",
    "Resolved":    "#2ecc71",
    "Closed":      "#2c3e50",
}

CATEGORY_ICONS = {
    "Road":        "🛣️",
    "Water":       "💧",
    "Electricity": "⚡",
    "General":     "📋",
}

PRIORITY_ICONS = {
    "Low":    "🟢",
    "Medium": "🟡",
    "High":   "🔴",
    "Urgent": "🚨",
}

STATUS_ICONS = {
    "Pending":     "⏳",
    "In Progress": "🔄",
    "Resolved":    "✅",
    "Closed":      "🔒",
}
