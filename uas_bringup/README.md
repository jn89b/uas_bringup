# `uas_bringup`

Staged launch profiles, configuration bundles, and readiness tooling for the
baseline UAS autonomy stack.

`uas_bringup` owns **orchestration only**:

- Starts the ROS 2 stack in a deliberate dependency order.
- Applies one coherent SITL or hardware parameter profile.
- Keeps gateway output disabled by default.
- Provides a readiness utility for confirming baseline or active-mission topics.
- Documents the operator sequence.

It contains no planner, controller, safety, MAVLink, or mission logic.

## Stack launched

```text
MAVROS (optional; normally started with your existing MAVROS config)
    ↓
uas_mavros_state_adapter
    ↓
uas_safety_supervisor
    ↓
uas_mission_manager
    ↓
uas_planner
    ↓
uas_guidance
    ↓
uas_command_arbiter
    ↓
uas_pymavlink_command_gateway
```

`uas_mission_input` is intentionally not launched. It is an operator-facing CLI
or future UI adapter and should be run only when you want to submit a mission.

## Packages expected in the workspace

```text
drone_interfaces
uas_core
uas_mavros_state_adapter
uas_safety_supervisor
uas_mission_manager
uas_planner
uas_guidance
uas_command_arbiter
uas_pymavlink_command_gateway
uas_bringup
```

## Build

```bash
cd ~/uas_autonomy_ws
colcon build --packages-select \
  drone_interfaces \
  uas_core \
  uas_mavros_state_adapter \
  uas_safety_supervisor \
  uas_mission_manager \
  uas_planner \
  uas_guidance \
  uas_command_arbiter \
  uas_pymavlink_command_gateway \
  uas_bringup \
  --symlink-install
source install/setup.bash
```

## SITL: safe baseline

Start your known-working ArduPilot SITL, MAVLink Router, and MAVROS connection
first. Then launch the autonomy stack:

```bash
ros2 launch uas_bringup sitl_stack.launch.py \
  gateway_connection_url:=udpin:0.0.0.0:14600
```

The default profile starts with:

```text
Gateway command output:     disabled
Attitude commands:          disabled
Body-rate commands:         disabled
Actuator commands:          disabled
```

That lets you observe the full path without transmitting aircraft-control
commands.

## Optional MAVROS launch

`start_mavros:=false` is the default. Use your existing MAVROS launch or
parameter file when possible. To use the optional basic MAVROS node wrapper:

```bash
ros2 launch uas_bringup sitl_stack.launch.py \
  start_mavros:=true \
  mavros_fcu_url:="udp://:14540@127.0.0.1:14550" \
  mavros_gcs_url:=""
```

The exact FCU URL must match your MAVLink Router/SITL endpoint plan.

## Readiness check

Baseline infrastructure check:

```bash
ros2 run uas_bringup stack_readiness --mode baseline --timeout-s 10
```

After a mission is accepted and autonomy is executing:

```bash
ros2 run uas_bringup stack_readiness --mode active --timeout-s 10
```

## Hardware profile

```bash
ros2 launch uas_bringup hardware_stack.launch.py \
  gateway_connection_url:=udpin:0.0.0.0:14600
```

Hardware is intentionally more conservative:

```text
EKF validity inference:      disabled
Battery validity required:   enabled
Gateway output:              disabled
Attitude/body-rate/actuator: disabled
```

## Command-output progression

1. Run the safe baseline; leave gateway output disabled.
2. Submit a route or loiter mission.
3. Verify `/planner/origin`, `/trajectory`, `/guidance/command`, and
   `/autonomy/approved_command`.
4. Validate that Guided-mode exit and expired commands stop the command path.
5. Enable **navigation-level** output first if you choose to test vehicle output.
6. Do not enable `ATTITUDE_THRUST` until the gateway performs verified ROS
   ENU → MAVLink NED/FRD attitude conversion in SITL.

## Documentation

- [Architecture](docs/architecture.md)
- [Launch profiles](docs/launch_profiles.md)
- [SITL baseline checklist](docs/sitl_baseline.md)
- [Hardware checklist](docs/hardware.md)
- [Readiness utility](docs/readiness.md)
