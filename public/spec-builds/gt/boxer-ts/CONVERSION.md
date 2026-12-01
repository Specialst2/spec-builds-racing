# Boxer MTS: converted from Speed Dreams

- Source: https://forge.a-lec.org/speed-dreams/srw-boxer-ts/src/commit/1c15ada782ece65dd4d35f380703cca388b13088
- Authors: chad3006
- Licence: Free Art License 1.3, GNU GPL 2.0 or later; the shared wheel wheel0.acc: FAL-1.3 (Speed Dreams' default for its data)
- Physics: a patch on the `amg-gt3` model (chosen with --base).
- Sound: its own engine sample (srw-boxer-ts.wav), resampled to Speed Dreams' pitch at each rpm of the bank (rpm scale 1.4: the sample's own pitch at 4093 rpm), at Speed Dreams' loudness on and off throttle

## Aero

Speed Dreams' downforce at rest height (N per (m/s)²): front 0.057, rear 0.767; drag 0.449.
Driven in the game's simulation after the fit: front 0.045, rear 0.771; drag 0.451.

## Driven headless

- Top speed 324 km/h, 0–100 km/h in 3.6 s, stopping from 100 km/h in 28.7 m.
- A lap of the bundled circuit on the autopilot: 145.62 s, 0.0 s off track.

## Mapping

| Speed Dreams | Profile | Value |
| --- | --- | --- |
| Car/mass | `config.chassis.totalMassKg` | 1527 |
| Car/front-rear weight repartition | `config.chassis.frontWeightFraction` | 0.387 |
| Front Axle/xpos − Rear Axle/xpos | `config.chassis.wheelbase` | 2.445 |
| Front Left − Front Right Wheel/ypos | `config.chassis.trackWidthFront` | 1.539 |
| Rear Left − Rear Right Wheel/ypos | `config.chassis.trackWidthRear` | 1.59 |
| Car/GC height + ride heights (weighted by the front share) | `config.chassis.cgHeight` | 0.32807 |
| Car/mass, mass repartition coefficient, body length/width/height (simuv5's box) | `config.chassis.inertia` | {"roll":165.87,"pitch":699.35,"yaw":758.36} |
| Front wheels/inertia + Front Axle/inertia ÷ 2 | `config.chassis.wheelInertiaFront` | 1.5728 |
| Rear wheels/inertia + Rear Axle/inertia ÷ 2 | `config.chassis.wheelInertiaRear` | 2.194 |
| Steer/steer lock | `config.chassis.maxRoadWheelDeg` | 30 |
| Front wheels/camber (the garage's range, to hold it) | `frontCamberRange` | [-5,-1.5] |
| Rear wheels/camber (the garage's range, to hold it) | `rearCamberRange` | [-3.2,-1] |
| Engine/data points (rpm, Tq): crank power = Tq × ω | `config.engine.powerCurve` | [12 points] |
| Engine/tickover | `config.engine.idleRpm` | 1250 |
| Engine/inertia | `config.engine.inertia` | 0.125 |
| Engine/brake linear coefficient × ω + brake coefficient × max torque | `config.engine.coastCurve` | [[0,0],[1450,27.055],[2900,31.611],[4350,36.166],[5800,40.721],[7250,45.276]] |
| Features/realistic rev limiter (a 0.1 s cut) | `config.engine.limiterCutS` | 0.1 |
| Engine/turbo (the telemetry's boost; the torque curve already holds it) | `turbo` | true |
| Engine/fuel cons factor (at peak power) | `fuelLPerS1000Rpm` | 0.0045797 |
| Gearbox/gears/1…n/ratio | `config.gearbox.ratios` | [7 points] |
| Gearbox/gears/r/ratio | `config.gearbox.reverse` | 3 |
| Central Differential/ratio | `config.gearbox.finalDrive` | 3.44 |
| Gearbox/gears/*/efficiency × the differential's efficiency | `config.gearbox.efficiency` | 0.91124 |
| Gearbox/shift time | `config.gearbox.shiftTimeS` | 0.05 |
| Gearbox/shift time | `config.gearbox.downshiftTimeS` | 0.05 |
| Gearbox/shift time (no drive through a change) | `config.gearbox.shiftTorqueFraction` | 0 |
| Gearbox/gears (the garage's one gear set) | `config.gearSets` | [{"ratios":[3.91,2.29,1.58,1.18,0.94,0.79,0.62],"reverse":3,"finalDrive":3.44}] |
| Engine/revs limiter | `config.gearbox.gears.redline_rpm` | 7250 |
| Engine/data points, Gearbox/gears (where the next gear pulls harder) | `config.gearbox.gears.upshift_rpm` | 7100 |
| the up-shift point × the mean gear step | `config.gearbox.gears.downshift_rpm` | 4923.5 |
| Engine/revs limiter (the base's share of it) | `config.gearbox.gears.brake_downshift_rpm` | 6130.9 |
| Engine/revs limiter, tickover (the base's bite as a share) | `config.clutch.biteRpm` | 2238.3 |
| Engine/revs limiter, tickover (the base's lock as a share) | `config.clutch.lockRpm` | 3114.1 |
| Engine/data points (1.5 × its maximum torque) | `config.clutch.maxTorqueNm` | 1125 |
| Central Differential/type LIMITED SLIP, max slip bias | `config.differential.settings.power` | 0.75 |
| Central Differential/type LIMITED SLIP, coast max slip bias | `config.differential.settings.coast` | 0 |
| Central Differential/type LIMITED SLIP | `config.differential.settings.preload` | 0 |
| Brake System/max pressure × (disk diameter / 2 × piston area × mu) of a front and a rear wheel | `config.brakes.maxTorqueNm` | 9949.5 |
| Brake System/front-rear brake repartition and the discs (front wheel's share) | `config.brakes.front_bias` | 0.61194 |
| Front wheels/rim diameter, tire width, tire height-width ratio | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.front` | {"width":0.245,"radius":0.33975,"rimRadius":0.254} |
| Rear wheels/rim diameter, tire width, tire height-width ratio | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.rear` | {"width":0.305,"radius":0.3455,"rimRadius":0.254} |
| Wheels/mu × load factor (operating load, load factor min/max) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.modelData.dyCurve` | [13 points] |
| Wheels/mu × load factor (the same both ways in Speed Dreams) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.modelData.dxCurve` | [13 points] |
| Front wheels/stiffness, dynamic friction, elasticity factor (the magic formula's peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.modelData.friction_limit_angle` | 14.351 |
| Front wheels/stiffness, dynamic friction, elasticity factor (the same peak slip both ways) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.modelData.slip_ratio_limit` | 0.24786 |
| the same peak slip both ways | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.modelData.longStiffnessMult` | 1.0322 |
| Speed Dreams' peak slip doesn't move with load | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.modelData.peakSlipLoadGain` | 0 |
| Front wheels/dynamic friction | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.modelData.use_slip_falloff` | true |
| Front wheels/dynamic friction (the sliding force over the peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.modelData.falloff_level` | 0.65 |
| Front wheels/stiffness, dynamic friction, elasticity factor (the curve at twice the peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.modelData.falloff_slope` | 0.25142 |
| Wheels/mu (rear) × load factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.rearOverride.modelData.dyCurve` | [13 points] |
| Wheels/mu (rear) × load factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.rearOverride.modelData.dxCurve` | [13 points] |
| Rear wheels/stiffness, dynamic friction, elasticity factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.rearOverride.modelData.friction_limit_angle` | 14.351 |
| Speed Dreams' peak slip doesn't move with load | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.rearOverride.modelData.peakSlipLoadGain` | 0 |
| the same peak slip both ways | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.rearOverride.modelData.longStiffnessMult` | 1.0322 |
| Front wheels/rim diameter, tire width, tire height-width ratio | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.front` | {"width":0.245,"radius":0.33975,"rimRadius":0.254} |
| Rear wheels/rim diameter, tire width, tire height-width ratio | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.rear` | {"width":0.305,"radius":0.3455,"rimRadius":0.254} |
| Wheels/mu × load factor (operating load, load factor min/max) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.modelData.dyCurve` | [13 points] |
| Wheels/mu × load factor (the same both ways in Speed Dreams) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.modelData.dxCurve` | [13 points] |
| Front wheels/stiffness, dynamic friction, elasticity factor (the magic formula's peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.modelData.friction_limit_angle` | 14.351 |
| Front wheels/stiffness, dynamic friction, elasticity factor (the same peak slip both ways) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.modelData.slip_ratio_limit` | 0.24786 |
| the same peak slip both ways | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.modelData.longStiffnessMult` | 1.0322 |
| Speed Dreams' peak slip doesn't move with load | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.modelData.peakSlipLoadGain` | 0 |
| Front wheels/dynamic friction | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.modelData.use_slip_falloff` | true |
| Front wheels/dynamic friction (the sliding force over the peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.modelData.falloff_level` | 0.65 |
| Front wheels/stiffness, dynamic friction, elasticity factor (the curve at twice the peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.modelData.falloff_slope` | 0.25142 |
| Wheels/mu (rear) × load factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.rearOverride.modelData.dyCurve` | [13 points] |
| Wheels/mu (rear) × load factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.rearOverride.modelData.dxCurve` | [13 points] |
| Rear wheels/stiffness, dynamic friction, elasticity factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.rearOverride.modelData.friction_limit_angle` | 14.351 |
| Speed Dreams' peak slip doesn't move with load | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.rearOverride.modelData.peakSlipLoadGain` | 0 |
| the same peak slip both ways | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.rearOverride.modelData.longStiffnessMult` | 1.0322 |
| Front wheels/rim diameter, tire width, tire height-width ratio | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.front` | {"width":0.245,"radius":0.33975,"rimRadius":0.254} |
| Rear wheels/rim diameter, tire width, tire height-width ratio | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.rear` | {"width":0.305,"radius":0.3455,"rimRadius":0.254} |
| Wheels/mu × load factor (operating load, load factor min/max) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.modelData.dyCurve` | [13 points] |
| Wheels/mu × load factor (the same both ways in Speed Dreams) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.modelData.dxCurve` | [13 points] |
| Front wheels/stiffness, dynamic friction, elasticity factor (the magic formula's peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.modelData.friction_limit_angle` | 14.351 |
| Front wheels/stiffness, dynamic friction, elasticity factor (the same peak slip both ways) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.modelData.slip_ratio_limit` | 0.24786 |
| the same peak slip both ways | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.modelData.longStiffnessMult` | 1.0322 |
| Speed Dreams' peak slip doesn't move with load | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.modelData.peakSlipLoadGain` | 0 |
| Front wheels/dynamic friction | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.modelData.use_slip_falloff` | true |
| Front wheels/dynamic friction (the sliding force over the peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.modelData.falloff_level` | 0.65 |
| Front wheels/stiffness, dynamic friction, elasticity factor (the curve at twice the peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.modelData.falloff_slope` | 0.25142 |
| Wheels/mu (rear) × load factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.rearOverride.modelData.dyCurve` | [13 points] |
| Wheels/mu (rear) × load factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.rearOverride.modelData.dxCurve` | [13 points] |
| Rear wheels/stiffness, dynamic friction, elasticity factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.rearOverride.modelData.friction_limit_angle` | 14.351 |
| Speed Dreams' peak slip doesn't move with load | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.rearOverride.modelData.peakSlipLoadGain` | 0 |
| the same peak slip both ways | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.rearOverride.modelData.longStiffnessMult` | 1.0322 |
| Front wheels/rim diameter, tire width, tire height-width ratio | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.front` | {"width":0.245,"radius":0.33975,"rimRadius":0.254} |
| Rear wheels/rim diameter, tire width, tire height-width ratio | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.rear` | {"width":0.305,"radius":0.3455,"rimRadius":0.254} |
| Wheels/mu × load factor (operating load, load factor min/max) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.modelData.dyCurve` | [13 points] |
| Wheels/mu × load factor (the same both ways in Speed Dreams) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.modelData.dxCurve` | [13 points] |
| Front wheels/stiffness, dynamic friction, elasticity factor (the magic formula's peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.modelData.friction_limit_angle` | 14.351 |
| Front wheels/stiffness, dynamic friction, elasticity factor (the same peak slip both ways) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.modelData.slip_ratio_limit` | 0.24786 |
| the same peak slip both ways | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.modelData.longStiffnessMult` | 1.0322 |
| Speed Dreams' peak slip doesn't move with load | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.modelData.peakSlipLoadGain` | 0 |
| Front wheels/dynamic friction | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.modelData.use_slip_falloff` | true |
| Front wheels/dynamic friction (the sliding force over the peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.modelData.falloff_level` | 0.65 |
| Front wheels/stiffness, dynamic friction, elasticity factor (the curve at twice the peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.modelData.falloff_slope` | 0.25142 |
| Wheels/mu (rear) × load factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.rearOverride.modelData.dyCurve` | [13 points] |
| Wheels/mu (rear) × load factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.rearOverride.modelData.dxCurve` | [13 points] |
| Rear wheels/stiffness, dynamic friction, elasticity factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.rearOverride.modelData.friction_limit_angle` | 14.351 |
| Speed Dreams' peak slip doesn't move with load | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.rearOverride.modelData.peakSlipLoadGain` | 0 |
| the same peak slip both ways | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.rearOverride.modelData.longStiffnessMult` | 1.0322 |
| Front wheels/rim diameter, tire width, tire height-width ratio | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.front` | {"width":0.245,"radius":0.33975,"rimRadius":0.254} |
| Rear wheels/rim diameter, tire width, tire height-width ratio | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.rear` | {"width":0.305,"radius":0.3455,"rimRadius":0.254} |
| Wheels/mu × load factor (operating load, load factor min/max) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.modelData.dyCurve` | [13 points] |
| Wheels/mu × load factor (the same both ways in Speed Dreams) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.modelData.dxCurve` | [13 points] |
| Front wheels/stiffness, dynamic friction, elasticity factor (the magic formula's peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.modelData.friction_limit_angle` | 14.351 |
| Front wheels/stiffness, dynamic friction, elasticity factor (the same peak slip both ways) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.modelData.slip_ratio_limit` | 0.24786 |
| the same peak slip both ways | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.modelData.longStiffnessMult` | 1.0322 |
| Speed Dreams' peak slip doesn't move with load | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.modelData.peakSlipLoadGain` | 0 |
| Front wheels/dynamic friction | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.modelData.use_slip_falloff` | true |
| Front wheels/dynamic friction (the sliding force over the peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.modelData.falloff_level` | 0.65 |
| Front wheels/stiffness, dynamic friction, elasticity factor (the curve at twice the peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.modelData.falloff_slope` | 0.25142 |
| Wheels/mu (rear) × load factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.rearOverride.modelData.dyCurve` | [13 points] |
| Wheels/mu (rear) × load factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.rearOverride.modelData.dxCurve` | [13 points] |
| Rear wheels/stiffness, dynamic friction, elasticity factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.rearOverride.modelData.friction_limit_angle` | 14.351 |
| Speed Dreams' peak slip doesn't move with load | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.rearOverride.modelData.peakSlipLoadGain` | 0 |
| the same peak slip both ways | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.rearOverride.modelData.longStiffnessMult` | 1.0322 |
| Front suspensions/spring × bellcrank² (Speed Dreams' N/m) | `config.suspensions.front.springs.wheel_rate` | 71700 |
| Front suspensions (no helper spring) | `config.suspensions.front.springs.helper_rate` | 0 |
| Front Anti-Roll Bar/spring × the suspension's bellcrank | `config.suspensions.front.arb` | 9530 |
| Front wheels/camber | `config.suspensions.front.staticCamber` | -5 |
| Front wheels/ride height − Front suspensions/packers | `config.suspensions.front.bumpStop.range` | 0.075 |
| Front suspensions/suspension course − ride height | `config.suspensions.front.droopTravel` | 0.08 |
| Front suspensions/slow & fast bump & rebound × bellcrank² | `config.suspensions.dampers_controller.front.base` | {"slow_bump":5350,"slow_rebound":2790,"fast_bump":640,"fast_rebound":220} |
| Front suspensions/bump limit velocity ÷ bellcrank | `config.suspensions.dampers_controller.front.fastThresholdMs` | 0.5 |
| Front suspensions/rebound limit velocity ÷ bellcrank | `config.suspensions.dampers_controller.front.fastReboundThresholdMs` | 0.5 |
| (Speed Dreams' dampers are the corners' only: no heave damper) | `config.suspensions.dampers_controller.front.heave` | {"slow_bump":0,"slow_rebound":0,"fast_bump":0,"fast_rebound":0} |
| (Speed Dreams' dampers are the corners' only: no roll damper) | `config.suspensions.dampers_controller.front.roll` | {"slow_bump":0,"slow_rebound":0,"fast_bump":0,"fast_rebound":0} |
| (Speed Dreams' dampers are the corners' only: no pitch damper) | `config.suspensions.dampers_controller.front.pitch` | {"slow_bump":0,"slow_rebound":0,"fast_bump":0,"fast_rebound":0} |
| Rear suspensions/spring × bellcrank² (Speed Dreams' N/m) | `config.suspensions.rear.springs.wheel_rate` | 104970 |
| Rear suspensions (no helper spring) | `config.suspensions.rear.springs.helper_rate` | 0 |
| Rear Anti-Roll Bar/spring × the suspension's bellcrank | `config.suspensions.rear.arb` | 46500 |
| Rear wheels/camber | `config.suspensions.rear.staticCamber` | -2.5 |
| Rear wheels/ride height − Rear suspensions/packers | `config.suspensions.rear.bumpStop.range` | 0.08 |
| Rear suspensions/suspension course − ride height | `config.suspensions.rear.droopTravel` | 0.115 |
| Rear suspensions/slow & fast bump & rebound × bellcrank² | `config.suspensions.dampers_controller.rear.base` | {"slow_bump":4360,"slow_rebound":4900,"fast_bump":1070,"fast_rebound":1030} |
| Rear suspensions/bump limit velocity ÷ bellcrank | `config.suspensions.dampers_controller.rear.fastThresholdMs` | 0.5 |
| Rear suspensions/rebound limit velocity ÷ bellcrank | `config.suspensions.dampers_controller.rear.fastReboundThresholdMs` | 0.5 |
| (Speed Dreams' dampers are the corners' only: no heave damper) | `config.suspensions.dampers_controller.rear.heave` | {"slow_bump":0,"slow_rebound":0,"fast_bump":0,"fast_rebound":0} |
| (Speed Dreams' dampers are the corners' only: no roll damper) | `config.suspensions.dampers_controller.rear.roll` | {"slow_bump":0,"slow_rebound":0,"fast_bump":0,"fast_rebound":0} |
| (Speed Dreams' dampers are the corners' only: no pitch damper) | `config.suspensions.dampers_controller.rear.pitch` | {"slow_bump":0,"slow_rebound":0,"fast_bump":0,"fast_rebound":0} |
| Front wheels/ride height | `config.aero.front_target_height` | 0.075 |
| Rear wheels/ride height | `config.aero.rear_target_height` | 0.08 |
| Car/GC height (the floor is the reference plane) | `config.aero.floorOffsetY` | -0.25 |
| Wheels/mu at the static loads (1.47 against the base's 1.93) | `padLateralMu` | 1.244 |
| Wheels/mu at the static loads (the braking guide's grip) | `braking.lowG` | 1.2974 |

## Not carried

- unsprung masses: the XML has no wheel mass (Speed Dreams' default is 20 kg); the base's kept
- Drivetrain/type 4WD: the base drives one axle; this car drives its rear wheels only
- Wheels/pressure, temperatures, hysteresis, wear, cooling factors: Speed Dreams' own heat and wear model; the base's tyre heat, wear and pressure model is kept
- Wheels/camber's grip term (1 + 0.05 sin(−18 × camber)): the base's camber model applies
- Brakes/inertia, Clutch/inertia, Drivetrain/inertia: unused or lost in simuv5
- Engine/turbo rpm, turbo factor, turbo lag, capacity, cylinders: unused by simuv5 (the sound's turbo only)
- Front & Rear Axle/roll center height: unused by simuv5 (its roll centre is the ground); the base's suspension geometry is kept
- Car/fuel tank, initial fuel: the base's fuel model and tank
- Features/enable abs, enable tcl, enable esp: the base's driver aids
