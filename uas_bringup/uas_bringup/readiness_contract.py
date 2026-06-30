from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable


TOPIC_PROFILES: dict[str, tuple[str, ...]] = {
    "baseline": (
        "vehicle_state",
        "vehicle_health",
        "safety_status",
        "autonomy_status",
        "planner_origin",
        "planner_status",
        "gateway_status",
    ),
    "active": (
        "vehicle_state",
        "vehicle_health",
        "safety_status",
        "autonomy_status",
        "planner_origin",
        "planner_status",
        "active_goal",
        "trajectory",
        "guidance_command",
        "approved_command",
        "gateway_status",
    ),
}


def profile_topics(mode: str) -> tuple[str, ...]:
    normalized = mode.strip().lower()
    if normalized not in TOPIC_PROFILES:
        choices = ", ".join(sorted(TOPIC_PROFILES))
        raise ValueError(f"mode must be one of: {choices}")
    return TOPIC_PROFILES[normalized]


@dataclass
class ReadinessTracker:
    """Pure timestamp tracker used by the ROS readiness utility."""

    expected_topics: tuple[str, ...]
    last_received_s: dict[str, float] = field(default_factory=dict)

    def mark_received(self, topic_key: str, now_s: float) -> None:
        if topic_key not in self.expected_topics:
            raise KeyError(f"unexpected topic key: {topic_key}")
        self.last_received_s[topic_key] = now_s

    def missing(self) -> tuple[str, ...]:
        return tuple(
            topic_key
            for topic_key in self.expected_topics
            if topic_key not in self.last_received_s
        )

    def report(self, now_s: float) -> dict[str, object]:
        received = {
            topic_key: round(max(0.0, now_s - received_at_s), 3)
            for topic_key, received_at_s in sorted(self.last_received_s.items())
        }
        missing = self.missing()
        return {
            "ready": not missing,
            "expected": list(self.expected_topics),
            "received_age_s": received,
            "missing": list(missing),
        }
