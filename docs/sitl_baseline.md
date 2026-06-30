# SITL Baseline Checklist

## 1. Build and source

```bash
cd ~/uas_autonomy_ws
colcon build --symlink-install
source install/setup.bash
```

## 2. Start vehicle and telemetry infrastructure

Start:

```text
ArduPilot SITL
MAVLink Router
MAVROS
```

Confirm MAVROS topics are active before launching autonomy:

```bash
ros2 topic echo /mavros/state --once
ros2 topic echo /mavros/local_position/pose --once
ros2 topic echo /mavros/global_position/global --once
```

## 3. Start safe autonomy bringup

```bash
ros2 launch uas_bringup sitl_stack.launch.py \
  gateway_connection_url:=udpin:0.0.0.0:14600
```

## 4. Confirm baseline readiness

```bash
ros2 run uas_bringup stack_readiness --mode baseline --timeout-s 10
```

Expected: vehicle state, health, safety status, autonomy status, planner origin,
planner status, and gateway status all report.

## 5. Submit a mission

```bash
ros2 run uas_mission_input mission_request_cli \
  --file /path/to/loiter.json
```

Check:

```bash
ros2 topic echo /mission/active_goal --once
ros2 topic echo /planner/origin --once
ros2 topic echo /trajectory --once
```

## 6. Enable autonomy only after Guided is selected

```bash
ros2 service call /autonomy/enable drone_interfaces/srv/EnableAutonomy \
  "{requested_by: operator, require_guided_mode: true}"
```

Then verify the active flow:

```bash
ros2 run uas_bringup stack_readiness --mode active --timeout-s 10
```

The gateway output remains disabled, so this validates the full ROS command
chain without allowing MAVLink control output.

## 7. Fault injection checks

- Leave Guided mode: guidance and approved commands should stop.
- Let trajectory expire: guidance should stop.
- Enable `/safety/set_local_inhibit`: safety should block the arbiter and
  gateway.
- Disable autonomy: authority should be revoked.

## 8. Output enablement progression

Start with the gateway service while still using only reviewed command levels:

```bash
ros2 service call /gateway/set_command_output_enabled std_srvs/srv/SetBool \
  "{data: true}"
```

Do not enable attitude, body-rate, or actuator output until gateway frame
conversion and failure behavior are validated in SITL.
