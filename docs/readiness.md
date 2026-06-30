# Readiness Utility

`stack_readiness` verifies that the expected topics have published at least one
message within a configured timeout window.

## Baseline mode

```bash
ros2 run uas_bringup stack_readiness --mode baseline --timeout-s 10
```

Checks:

```text
/vehicle/state
/vehicle/health
/safety/status
/autonomy/status
/planner/origin
/planner/status
/gateway/status
```

## Active mode

```bash
ros2 run uas_bringup stack_readiness --mode active --timeout-s 10
```

Adds:

```text
/mission/active_goal
/trajectory
/guidance/command
/autonomy/approved_command
```

A readiness success only confirms message flow. It does not prove control signs,
frame consistency, or flight safety.
