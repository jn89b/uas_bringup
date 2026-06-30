from __future__ import annotations

import argparse
import json
import time
from typing import Any

import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from std_msgs.msg import String
from drone_interfaces.msg import (
    ApprovedVehicleCommand,
    AutonomyStatus,
    CommandGatewayStatus,
    GuidanceCommand,
    MissionGoal,
    SafetyStatus,
    Trajectory,
    VehicleHealth,
    VehicleState,
)

from .readiness_contract import ReadinessTracker, profile_topics


TOPIC_TYPES: dict[str, tuple[str, Any]] = {
    "vehicle_state": ("/vehicle/state", VehicleState),
    "vehicle_health": ("/vehicle/health", VehicleHealth),
    "safety_status": ("/safety/status", SafetyStatus),
    "autonomy_status": ("/autonomy/status", AutonomyStatus),
    "planner_origin": ("/planner/origin", String),
    "planner_status": ("/planner/status", String),
    "active_goal": ("/mission/active_goal", MissionGoal),
    "trajectory": ("/trajectory", Trajectory),
    "guidance_command": ("/guidance/command", GuidanceCommand),
    "approved_command": ("/autonomy/approved_command", ApprovedVehicleCommand),
    "gateway_status": ("/gateway/status", CommandGatewayStatus),
}


class StackReadiness(Node):
    def __init__(self, mode: str) -> None:
        super().__init__("uas_stack_readiness")
        expected = profile_topics(mode)
        self._tracker = ReadinessTracker(expected)
        self._start_s = self._now_s()

        reliable = QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE)
        latched = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )

        for key in expected:
            topic, message_type = TOPIC_TYPES[key]
            qos = latched if key in {
                "safety_status",
                "autonomy_status",
                "planner_origin",
                "planner_status",
                "active_goal",
                "trajectory",
            } else reliable
            self.create_subscription(
                message_type,
                topic,
                lambda _message, topic_key=key: self._tracker.mark_received(
                    topic_key, self._now_s()
                ),
                qos,
            )

    def _now_s(self) -> float:
        return self.get_clock().now().nanoseconds * 1e-9

    def report(self) -> dict[str, object]:
        return self._tracker.report(self._now_s())


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Confirm expected UAS autonomy stack topics are active."
    )
    parser.add_argument(
        "--mode",
        choices=("baseline", "active"),
        default="baseline",
        help="baseline checks infrastructure; active also checks mission command flow.",
    )
    parser.add_argument(
        "--timeout-s",
        type=float,
        default=10.0,
        help="Maximum wall-clock time to wait for all required topics.",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Only print the final JSON report.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.timeout_s <= 0.0:
        raise SystemExit("--timeout-s must be positive")

    rclpy.init()
    node = StackReadiness(args.mode)
    deadline = time.monotonic() + args.timeout_s
    last_print = 0.0
    try:
        while rclpy.ok() and time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.1)
            report = node.report()
            if report["ready"]:
                print(json.dumps(report, indent=2, sort_keys=True))
                raise SystemExit(0)
            if not args.quiet and time.monotonic() - last_print >= 1.0:
                print(json.dumps(report, sort_keys=True))
                last_print = time.monotonic()

        report = node.report()
        print(json.dumps(report, indent=2, sort_keys=True))
        raise SystemExit(0 if report["ready"] else 1)
    finally:
        node.destroy_node()
        rclpy.shutdown()
