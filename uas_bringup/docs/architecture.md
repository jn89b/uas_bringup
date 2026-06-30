# Bringup Architecture

`uas_bringup` is the deployment boundary for the autonomy stack.

```mermaid
flowchart TB
    MROUTER[MAVLink Router]
    MAVROS[MAVROS]
    ADAPTER[State Adapter]
    SAFETY[Safety Supervisor]
    MISSION[Mission Manager]
    PLANNER[Planner]
    GUIDANCE[Guidance]
    ARBITER[Command Arbiter]
    GATEWAY[PyMAVLink Gateway]

    MROUTER --> MAVROS
    MAVROS --> ADAPTER
    ADAPTER --> SAFETY
    SAFETY --> MISSION
    MISSION --> PLANNER
    PLANNER --> GUIDANCE
    GUIDANCE --> ARBITER
    SAFETY --> ARBITER
    MISSION --> ARBITER
    ARBITER --> GATEWAY
    MROUTER <--> GATEWAY
```

## Why staging is used

ROS nodes should tolerate arbitrary startup order, but staged launch makes
logs, diagnosis, and initial topic discovery easier:

```text
0.00 s: State adapter
0.25 s: Safety supervisor
0.50 s: Mission manager
0.75 s: Planner
1.00 s: Guidance
1.25 s: Command arbiter
1.50 s: PyMAVLink gateway
```

The stages are not a safety mechanism. Every downstream command layer still
fails closed if state, safety, authority, mode, heartbeat, or expiry checks are
missing.
