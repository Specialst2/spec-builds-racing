# Taipan LTS-R: converted from Speed Dreams

- Source: https://forge.a-lec.org/speed-dreams/ls1-taipan-ltsr/src/commit/2d6e57acab8e2eb2e5147dfb3e205c14b324121a
- Authors: ViPer, Eric Espie, Bernhard Wymann, Andrew Sumner
- Licence: Free Art License 1.3, GNU GPL 2.0 or later, CC0 1.0; the shared wheel wheel0.acc: FAL-1.3 (Speed Dreams' default for its data); the shared engine sample v10_raw.wav: CC0-1.0 (SoundCredits.txt)
- Physics: a patch on the `amg-gt3` model (its category LS-GT1 is gt3 (amg-gt3); nearest in mass, power and weight split).
- Sound: its own engine sample (v10_raw.wav), resampled to Speed Dreams' pitch at each rpm of the bank (rpm scale 1.05: the sample's own pitch at 5457 rpm), at Speed Dreams' loudness on and off throttle

## Aero

Speed Dreams' downforce at rest height (N per (m/s)²): front 0.834, rear 0.952; drag 0.608.
Driven in the game's simulation after the fit: front 0.832, rear 0.955; drag 0.612.

## Driven headless

- Top speed 292 km/h, 0–100 km/h in 4.2 s, stopping from 100 km/h in 29.1 m.
- A lap of the bundled circuit on the autopilot: 145.02 s, 0.0 s off track.

## Mapping

| Speed Dreams | Profile | Value |
| --- | --- | --- |
| Car/mass | `config.chassis.totalMassKg` | 1215 |
| Car/front-rear weight repartition | `config.chassis.frontWeightFraction` | 0.48 |
| Front Axle/xpos − Rear Axle/xpos | `config.chassis.wheelbase` | 2.42 |
| Front Left − Front Right Wheel/ypos | `config.chassis.trackWidthFront` | 1.628 |
| Rear Left − Rear Right Wheel/ypos | `config.chassis.trackWidthRear` | 1.588 |
| Car/GC height + ride heights (weighted by the front share) | `config.chassis.cgHeight` | 0.31 |
| Car/mass, mass repartition coefficient, body length/width/height (simuv5's box) | `config.chassis.inertia` | {"roll":355.32,"pitch":1664.6,"yaw":1847} |
| Front wheels/mass | `config.chassis.unsprungMassFront` | 27.855 |
| Rear wheels/mass | `config.chassis.unsprungMassRear` | 32.22 |
| Front wheels/inertia + Front Axle/inertia ÷ 2 | `config.chassis.wheelInertiaFront` | 1.5516 |
| Rear wheels/inertia + Rear Axle/inertia ÷ 2 | `config.chassis.wheelInertiaRear` | 2.2955 |
| Steer/steer lock | `config.chassis.maxRoadWheelDeg` | 25 |
| Front wheels/camber (the garage's range, to hold it) | `frontCamberRange` | [-4,-1.5] |
| Rear wheels/camber (the garage's range, to hold it) | `rearCamberRange` | [-3.2,-1] |
| Engine/data points (rpm, Tq): crank power = Tq × ω | `config.engine.powerCurve` | [21 points] |
| Engine/tickover | `config.engine.idleRpm` | 1000 |
| Engine/inertia | `config.engine.inertia` | 0.17 |
| Engine/brake linear coefficient × ω + brake coefficient × max torque | `config.engine.coastCurve` | [[0,0],[1300,72.431],[2600,86.998],[3900,101.56],[5200,116.13],[6500,130.7]] |
| Engine/turbo (the telemetry's boost; the torque curve already holds it) | `turbo` | false |
| Engine/fuel cons factor (at peak power) | `fuelLPerS1000Rpm` | 0.0053264 |
| Gearbox/gears/1…n/ratio | `config.gearbox.ratios` | [2.66,1.7,1.26,1.02,0.9,0.8] |
| Gearbox/gears/r/ratio | `config.gearbox.reverse` | 2 |
| Rear Differential/ratio | `config.gearbox.finalDrive` | 3.35 |
| Gearbox/gears/*/efficiency × the differential's efficiency | `config.gearbox.efficiency` | 0.92878 |
| Gearbox/shift time | `config.gearbox.shiftTimeS` | 0.1 |
| Gearbox/shift time | `config.gearbox.downshiftTimeS` | 0.1 |
| Gearbox/shift time (no drive through a change) | `config.gearbox.shiftTorqueFraction` | 0 |
| Gearbox/gears (the garage's one gear set) | `config.gearSets` | [{"ratios":[2.66,1.7,1.26,1.02,0.9,0.8],"reverse":2,"finalDrive":3.35}] |
| Engine/revs limiter | `config.gearbox.gears.redline_rpm` | 6500 |
| Engine/data points, Gearbox/gears (where the next gear pulls harder) | `config.gearbox.gears.upshift_rpm` | 6350 |
| the up-shift point × the mean gear step | `config.gearbox.gears.downshift_rpm` | 4693.6 |
| Engine/revs limiter (the base's share of it) | `config.gearbox.gears.brake_downshift_rpm` | 5496.6 |
| Engine/revs limiter, tickover (the base's bite as a share) | `config.clutch.biteRpm` | 2006.7 |
| Engine/revs limiter, tickover (the base's lock as a share) | `config.clutch.lockRpm` | 2791.9 |
| Engine/data points (1.5 × its maximum torque) | `config.clutch.maxTorqueNm` | 1222.5 |
| Rear Differential/type LIMITED SLIP, max slip bias | `config.differential.settings.power` | 0.45 |
| Rear Differential/type LIMITED SLIP, coast max slip bias | `config.differential.settings.coast` | 0 |
| Rear Differential/type LIMITED SLIP | `config.differential.settings.preload` | 0 |
| Brake System/max pressure × (disk diameter / 2 × piston area × mu) of a front and a rear wheel | `config.brakes.maxTorqueNm` | 5134.6 |
| Brake System/front-rear brake repartition and the discs (front wheel's share) | `config.brakes.front_bias` | 0.63442 |
| Front wheels/rim diameter, tire width, tire height-width ratio | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.front` | {"width":0.315,"radius":0.3231,"rimRadius":0.2286} |
| Rear wheels/rim diameter, tire width, tire height-width ratio | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.rear` | {"width":0.345,"radius":0.34935,"rimRadius":0.2286} |
| Wheels/Compounds/soft/mu × load factor (operating load, load factor min/max) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.modelData.dyCurve` | [13 points] |
| Wheels/Compounds/soft/mu × load factor (the same both ways in Speed Dreams) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.modelData.dxCurve` | [13 points] |
| Front wheels/stiffness, dynamic friction, elasticity factor (the magic formula's peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.modelData.friction_limit_angle` | 8.4738 |
| Front wheels/stiffness, dynamic friction, elasticity factor (the same peak slip both ways) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.modelData.slip_ratio_limit` | 0.14736 |
| the same peak slip both ways | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.modelData.longStiffnessMult` | 1.011 |
| Speed Dreams' peak slip doesn't move with load | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.modelData.peakSlipLoadGain` | 0 |
| Front wheels/dynamic friction | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.modelData.use_slip_falloff` | true |
| Front wheels/dynamic friction (the sliding force over the peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.modelData.falloff_level` | 0.55 |
| Front wheels/stiffness, dynamic friction, elasticity factor (the curve at twice the peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.modelData.falloff_slope` | 0.72821 |
| Wheels/Compounds/soft/mu (rear) × load factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.rearOverride.modelData.dyCurve` | [13 points] |
| Wheels/Compounds/soft/mu (rear) × load factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.rearOverride.modelData.dxCurve` | [13 points] |
| Rear wheels/stiffness, dynamic friction, elasticity factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.rearOverride.modelData.friction_limit_angle` | 8.4738 |
| Speed Dreams' peak slip doesn't move with load | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.rearOverride.modelData.peakSlipLoadGain` | 0 |
| the same peak slip both ways | `config.tyreCompounds.PhysicsTyreCompound_GT3_Soft.rearOverride.modelData.longStiffnessMult` | 1.011 |
| Front wheels/rim diameter, tire width, tire height-width ratio | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.front` | {"width":0.315,"radius":0.3231,"rimRadius":0.2286} |
| Rear wheels/rim diameter, tire width, tire height-width ratio | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.rear` | {"width":0.345,"radius":0.34935,"rimRadius":0.2286} |
| Wheels/Compounds/medium/mu × load factor (operating load, load factor min/max) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.modelData.dyCurve` | [13 points] |
| Wheels/Compounds/medium/mu × load factor (the same both ways in Speed Dreams) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.modelData.dxCurve` | [13 points] |
| Front wheels/stiffness, dynamic friction, elasticity factor (the magic formula's peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.modelData.friction_limit_angle` | 8.4738 |
| Front wheels/stiffness, dynamic friction, elasticity factor (the same peak slip both ways) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.modelData.slip_ratio_limit` | 0.14736 |
| the same peak slip both ways | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.modelData.longStiffnessMult` | 1.011 |
| Speed Dreams' peak slip doesn't move with load | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.modelData.peakSlipLoadGain` | 0 |
| Front wheels/dynamic friction | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.modelData.use_slip_falloff` | true |
| Front wheels/dynamic friction (the sliding force over the peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.modelData.falloff_level` | 0.55 |
| Front wheels/stiffness, dynamic friction, elasticity factor (the curve at twice the peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.modelData.falloff_slope` | 0.72821 |
| Wheels/Compounds/medium/mu (rear) × load factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.rearOverride.modelData.dyCurve` | [13 points] |
| Wheels/Compounds/medium/mu (rear) × load factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.rearOverride.modelData.dxCurve` | [13 points] |
| Rear wheels/stiffness, dynamic friction, elasticity factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.rearOverride.modelData.friction_limit_angle` | 8.4738 |
| Speed Dreams' peak slip doesn't move with load | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.rearOverride.modelData.peakSlipLoadGain` | 0 |
| the same peak slip both ways | `config.tyreCompounds.PhysicsTyreCompound_GT3_Medium.rearOverride.modelData.longStiffnessMult` | 1.011 |
| Front wheels/rim diameter, tire width, tire height-width ratio | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.front` | {"width":0.315,"radius":0.3231,"rimRadius":0.2286} |
| Rear wheels/rim diameter, tire width, tire height-width ratio | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.rear` | {"width":0.345,"radius":0.34935,"rimRadius":0.2286} |
| Wheels/Compounds/hard/mu × load factor (operating load, load factor min/max) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.modelData.dyCurve` | [13 points] |
| Wheels/Compounds/hard/mu × load factor (the same both ways in Speed Dreams) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.modelData.dxCurve` | [13 points] |
| Front wheels/stiffness, dynamic friction, elasticity factor (the magic formula's peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.modelData.friction_limit_angle` | 8.4738 |
| Front wheels/stiffness, dynamic friction, elasticity factor (the same peak slip both ways) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.modelData.slip_ratio_limit` | 0.14736 |
| the same peak slip both ways | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.modelData.longStiffnessMult` | 1.011 |
| Speed Dreams' peak slip doesn't move with load | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.modelData.peakSlipLoadGain` | 0 |
| Front wheels/dynamic friction | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.modelData.use_slip_falloff` | true |
| Front wheels/dynamic friction (the sliding force over the peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.modelData.falloff_level` | 0.55 |
| Front wheels/stiffness, dynamic friction, elasticity factor (the curve at twice the peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.modelData.falloff_slope` | 0.72821 |
| Wheels/Compounds/hard/mu (rear) × load factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.rearOverride.modelData.dyCurve` | [13 points] |
| Wheels/Compounds/hard/mu (rear) × load factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.rearOverride.modelData.dxCurve` | [13 points] |
| Rear wheels/stiffness, dynamic friction, elasticity factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.rearOverride.modelData.friction_limit_angle` | 8.4738 |
| Speed Dreams' peak slip doesn't move with load | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.rearOverride.modelData.peakSlipLoadGain` | 0 |
| the same peak slip both ways | `config.tyreCompounds.PhysicsTyreCompound_GT3_Hard.rearOverride.modelData.longStiffnessMult` | 1.011 |
| Front wheels/rim diameter, tire width, tire height-width ratio | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.front` | {"width":0.315,"radius":0.3231,"rimRadius":0.2286} |
| Rear wheels/rim diameter, tire width, tire height-width ratio | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.rear` | {"width":0.345,"radius":0.34935,"rimRadius":0.2286} |
| Wheels/Compounds/wet/mu × load factor (operating load, load factor min/max) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.modelData.dyCurve` | [13 points] |
| Wheels/Compounds/wet/mu × load factor (the same both ways in Speed Dreams) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.modelData.dxCurve` | [13 points] |
| Front wheels/stiffness, dynamic friction, elasticity factor (the magic formula's peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.modelData.friction_limit_angle` | 8.4738 |
| Front wheels/stiffness, dynamic friction, elasticity factor (the same peak slip both ways) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.modelData.slip_ratio_limit` | 0.14736 |
| the same peak slip both ways | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.modelData.longStiffnessMult` | 1.011 |
| Speed Dreams' peak slip doesn't move with load | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.modelData.peakSlipLoadGain` | 0 |
| Front wheels/dynamic friction | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.modelData.use_slip_falloff` | true |
| Front wheels/dynamic friction (the sliding force over the peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.modelData.falloff_level` | 0.55 |
| Front wheels/stiffness, dynamic friction, elasticity factor (the curve at twice the peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.modelData.falloff_slope` | 0.72821 |
| Wheels/Compounds/wet/mu (rear) × load factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.rearOverride.modelData.dyCurve` | [13 points] |
| Wheels/Compounds/wet/mu (rear) × load factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.rearOverride.modelData.dxCurve` | [13 points] |
| Rear wheels/stiffness, dynamic friction, elasticity factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.rearOverride.modelData.friction_limit_angle` | 8.4738 |
| Speed Dreams' peak slip doesn't move with load | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.rearOverride.modelData.peakSlipLoadGain` | 0 |
| the same peak slip both ways | `config.tyreCompounds.PhysicsTyreCompound_GT3_Intermediate.rearOverride.modelData.longStiffnessMult` | 1.011 |
| Front wheels/rim diameter, tire width, tire height-width ratio | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.front` | {"width":0.315,"radius":0.3231,"rimRadius":0.2286} |
| Rear wheels/rim diameter, tire width, tire height-width ratio | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.rear` | {"width":0.345,"radius":0.34935,"rimRadius":0.2286} |
| Wheels/Compounds/extrem wet/mu × load factor (operating load, load factor min/max) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.modelData.dyCurve` | [13 points] |
| Wheels/Compounds/extrem wet/mu × load factor (the same both ways in Speed Dreams) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.modelData.dxCurve` | [13 points] |
| Front wheels/stiffness, dynamic friction, elasticity factor (the magic formula's peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.modelData.friction_limit_angle` | 8.4738 |
| Front wheels/stiffness, dynamic friction, elasticity factor (the same peak slip both ways) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.modelData.slip_ratio_limit` | 0.14736 |
| the same peak slip both ways | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.modelData.longStiffnessMult` | 1.011 |
| Speed Dreams' peak slip doesn't move with load | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.modelData.peakSlipLoadGain` | 0 |
| Front wheels/dynamic friction | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.modelData.use_slip_falloff` | true |
| Front wheels/dynamic friction (the sliding force over the peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.modelData.falloff_level` | 0.55 |
| Front wheels/stiffness, dynamic friction, elasticity factor (the curve at twice the peak) | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.modelData.falloff_slope` | 0.72821 |
| Wheels/Compounds/extrem wet/mu (rear) × load factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.rearOverride.modelData.dyCurve` | [13 points] |
| Wheels/Compounds/extrem wet/mu (rear) × load factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.rearOverride.modelData.dxCurve` | [13 points] |
| Rear wheels/stiffness, dynamic friction, elasticity factor | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.rearOverride.modelData.friction_limit_angle` | 8.4738 |
| Speed Dreams' peak slip doesn't move with load | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.rearOverride.modelData.peakSlipLoadGain` | 0 |
| the same peak slip both ways | `config.tyreCompounds.PhysicsTyreCompound_GT3_Wet.rearOverride.modelData.longStiffnessMult` | 1.011 |
| Front suspensions/spring × bellcrank² (Speed Dreams' N/m) | `config.suspensions.front.springs.wheel_rate` | 200000 |
| Front suspensions (no helper spring) | `config.suspensions.front.springs.helper_rate` | 0 |
| Front Anti-Roll Bar/spring × the suspension's bellcrank | `config.suspensions.front.arb` | 125000 |
| Front wheels/camber | `config.suspensions.front.staticCamber` | -3.5 |
| Front wheels/ride height − Front suspensions/packers | `config.suspensions.front.bumpStop.range` | 0.045 |
| Front suspensions/suspension course − ride height | `config.suspensions.front.droopTravel` | 0.03 |
| Front suspensions/slow & fast bump & rebound × bellcrank² | `config.suspensions.dampers_controller.front.base` | {"slow_bump":15000,"slow_rebound":18000,"fast_bump":7500,"fast_rebound":7500} |
| Front suspensions/bump limit velocity ÷ bellcrank | `config.suspensions.dampers_controller.front.fastThresholdMs` | 0.1 |
| Front suspensions/rebound limit velocity ÷ bellcrank | `config.suspensions.dampers_controller.front.fastReboundThresholdMs` | 0.1 |
| (Speed Dreams' dampers are the corners' only: no heave damper) | `config.suspensions.dampers_controller.front.heave` | {"slow_bump":0,"slow_rebound":0,"fast_bump":0,"fast_rebound":0} |
| (Speed Dreams' dampers are the corners' only: no roll damper) | `config.suspensions.dampers_controller.front.roll` | {"slow_bump":0,"slow_rebound":0,"fast_bump":0,"fast_rebound":0} |
| (Speed Dreams' dampers are the corners' only: no pitch damper) | `config.suspensions.dampers_controller.front.pitch` | {"slow_bump":0,"slow_rebound":0,"fast_bump":0,"fast_rebound":0} |
| Rear suspensions/spring × bellcrank² (Speed Dreams' N/m) | `config.suspensions.rear.springs.wheel_rate` | 140000 |
| Rear suspensions (no helper spring) | `config.suspensions.rear.springs.helper_rate` | 0 |
| Rear Anti-Roll Bar/spring × the suspension's bellcrank | `config.suspensions.rear.arb` | 25000 |
| Rear wheels/camber | `config.suspensions.rear.staticCamber` | -2.5 |
| Rear wheels/ride height − Rear suspensions/packers | `config.suspensions.rear.bumpStop.range` | 0.05 |
| Rear suspensions/suspension course − ride height | `config.suspensions.rear.droopTravel` | 0.07 |
| Rear suspensions/slow & fast bump & rebound × bellcrank² | `config.suspensions.dampers_controller.rear.base` | {"slow_bump":12000,"slow_rebound":18000,"fast_bump":7500,"fast_rebound":7500} |
| Rear suspensions/bump limit velocity ÷ bellcrank | `config.suspensions.dampers_controller.rear.fastThresholdMs` | 0.1 |
| Rear suspensions/rebound limit velocity ÷ bellcrank | `config.suspensions.dampers_controller.rear.fastReboundThresholdMs` | 0.1 |
| (Speed Dreams' dampers are the corners' only: no heave damper) | `config.suspensions.dampers_controller.rear.heave` | {"slow_bump":0,"slow_rebound":0,"fast_bump":0,"fast_rebound":0} |
| (Speed Dreams' dampers are the corners' only: no roll damper) | `config.suspensions.dampers_controller.rear.roll` | {"slow_bump":0,"slow_rebound":0,"fast_bump":0,"fast_rebound":0} |
| (Speed Dreams' dampers are the corners' only: no pitch damper) | `config.suspensions.dampers_controller.rear.pitch` | {"slow_bump":0,"slow_rebound":0,"fast_bump":0,"fast_rebound":0} |
| Front wheels/ride height | `config.aero.front_target_height` | 0.06 |
| Rear wheels/ride height | `config.aero.rear_target_height` | 0.06 |
| Car/GC height (the floor is the reference plane) | `config.aero.floorOffsetY` | -0.25 |
| Wheels/mu at the static loads (1.40 against the base's 1.93) | `padLateralMu` | 1.1816 |
| Wheels/mu at the static loads (the braking guide's grip) | `braking.lowG` | 1.2323 |

## Not carried

- Wheels/pressure, temperatures, hysteresis, wear, cooling factors: Speed Dreams' own heat and wear model; the base's tyre heat, wear and pressure model is kept
- Wheels/camber's grip term (1 + 0.05 sin(−18 × camber)): the base's camber model applies
- Brakes/inertia, Clutch/inertia, Drivetrain/inertia: unused or lost in simuv5
- Engine/turbo rpm, turbo factor, turbo lag, capacity, cylinders: unused by simuv5 (the sound's turbo only)
- Front & Rear Axle/roll center height: unused by simuv5 (its roll centre is the ground); the base's suspension geometry is kept
- Car/fuel tank, initial fuel: the base's fuel model and tank
- Features/enable abs, enable tcl, enable esp: the base's driver aids
