# Launch Profiles

## SITL profile

Use `sitl_stack.launch.py` for baseline integration.

It assumes a MAVROS node is already connected to SITL, unless you explicitly
set `start_mavros:=true`.

SITL-specific adaptations:

```text
EKF inference from valid local pose/GPS: enabled
Battery validity requirement:              disabled
Gateway output:                            disabled
Low-level command paths:                   disabled
```

## Hardware profile

Use `hardware_stack.launch.py` only after reviewing all parameters against the
aircraft and test plan.

Hardware-specific adaptations:

```text
EKF inference:                 disabled
Explicit EKF health input:     expected before flight
Battery validity requirement:  enabled
Gateway output:                disabled
Low-level command paths:       disabled
```

## Launch arguments

Both full-stack launches accept:

```text
start_mavros
mavros_fcu_url
mavros_gcs_url
gateway_connection_url
command_output_enabled
```

The SITL launch additionally accepts:

```text
allow_attitude_commands
```

Do not use `allow_attitude_commands:=true` until the gateway has an audited
ENU-to-MAVLink attitude conversion and it has been exercised in SITL.
