from typing import Tuple


def get_score_color(score: float) -> Tuple[str, str]:
    """Return (text_color, background_color) for a 0–100 score."""
    if score >= 80:
        return "#15803D", "#ECFDF3"  # success
    if score >= 60:
        return "#B7791F", "#FEFCE8"  # warning
    return "#DC2626", "#FEF2F2"      # error


def get_score_tone(score: float) -> str:
    """Return semantic tone name for a 0–100 score."""
    if score >= 80:
        return "success"
    if score >= 60:
        return "warning"
    return "error"


def get_score_label(score: float) -> str:
    """Concise, professional band label for a 0–100 score."""
    if score >= 90:
        return "Excellent"
    if score >= 80:
        return "Strong"
    if score >= 70:
        return "Good"
    if score >= 60:
        return "Fair"
    return "Needs Work"


def get_severity_style(severity: str) -> Tuple[str, str, str]:
    """
    Return (label, text_color, background_color) for an IssueDetail severity.
    Matches the values the backend emits in `detailed_feedback[].severity_level`.
    """
    level = (severity or "").lower()
    if level in ("critical", "high"):
        return level.title(), "#DC2626", "#FEF2F2"
    if level == "medium":
        return "Medium", "#B7791F", "#FEFCE8"
    return "Low", "#15803D", "#ECFDF3"
