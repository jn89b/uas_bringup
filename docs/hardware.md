# Hardware Bringup Checklist

The hardware profile is deliberately conservative. Before flight:

1. Verify the MAVLink Router endpoint used by MAVROS and the PyMAVLink gateway.
2. Verify `VehicleState` altitude datum semantics.
3. Configure an explicit EKF-validity source for the state adapter.
4. Verify home position, battery, GPS, and health gates.
5. Confirm all command-output interlocks begin disabled.
6. Confirm the pilot can exit Guided mode immediately.
7. Run the same mission and stale-command checks from the SITL checklist.
8. Do not enable low-level attitude commands until the ENU-to-MAVLink frame
   transformation has been independently verified.

The hardware profile is not a flight authorization or test-card substitute.
