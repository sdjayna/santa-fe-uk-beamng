# Vehicle validation

BeamNG 0.40.6.0 loaded the UK 2025 selector, named ZGE paint and right-hand driver camera on the private Bussage level. The vehicle physics reported six forward gears, 13.8 kWh and four 325 mm brake discs. Each tyre's configured radius was 368.75 mm. These results are from v0.4.1, before the v0.4.2 mass and instrument changes; a repeat on v0.4.2 is pending. A settled mass measurement including fluids and other runtime contributions is still needed.

## Specification corrections, 6 December 2026

Hyundai UK's April 2024 technical specification gives the 1.6 T-GDi PHEV 4WD engine 160 PS (117.6 kW) at 5,500 rpm and 265 Nm from 1,500 to 3,500 rpm. Combined output is 253 PS (186.1 kW) and 367 Nm. Kerb mass is 2,090-2,145 kg and the turning circle is 11.6 m. [Hyundai UK technical data, April 2024](https://hyundai.news/newsroom/dam/uk/models/20240418_santa_fe_pricing_specs/hyundai-santa-fe-technical-specs-0424.pdf)

The converter replaces the 212 Nm estimate with a 265 Nm curve interpolated between Hyundai's published points, adds 185 kg at the body floor for the 13.8 kWh pack and motor, and scales spring and damper rates by 9.6%. The scale implies a 1,927 kg donor mass; with the ballast the preset models 2,112 kg, inside Hyundai's 2,090-2,145 kg range. These are modelled values, not measured in game; a settled in-game mass including fluids and runtime contributions is still unmeasured.

## UK body and running gear

| Dimension | Donor | Fitted UK preset | Measurement |
| --- | ---: | ---: | --- |
| Body shell width | 2,062 mm | 1,900 mm | Transformed body mesh vertices in the installed archive |
| Extended mirror span | 2,348 mm | 2,206 mm | Outside tips of both transformed mirror meshes |
| Front track | 1,750 mm | 1,637 mm | Front tyre tread centres from the loaded JBeam |
| Rear track | 1,810 mm | 1,647 mm | Rear tyre tread centres from the loaded JBeam |
| Wheelbase | 2,770 mm | 2,815 mm | Longitudinal distance between the loaded front and rear tyre centres |

The mirror collision nodes were moved with their housings. The wheel centres moved inwards by 56.5 mm on each front corner and 81.5 mm on each rear corner. Both axles moved 22.5 mm away from the centre of the wheelbase. This uses Hyundai's published dimensions for the 20-inch setup and the 2,206 mm market reference for extended mirrors. Loaded tyre centres describe the rest geometry. Wheel alignment through suspension travel requires separate measurement. [Hyundai Motor Europe technical data](https://www.hyundai.news/newsroom/dam/eu/press-kits/20240807_press_kit_santa_fe/20240823-technical-data-santa-fe.pdf) · [Hyundai Baltic MY25 dimension drawing](https://cdn.modera.org/original/w/v152646478/upload/Pricelists/2025/01/santa-fe_kainos_lt.pdf#page=3)

On the private Bussage and Chalford map, the fitted Santa Fe completed 76 m in the left lane on The Hawthorns at up to 13.7 mph. It then covered 48 m on Knapp Lane at up to 10.7 mph, crossing under both decks and exiting the south portal. The two low-speed runs used scripted throttle, brake and steering inputs. BeamNG recorded zero external damage flags on both. The parked car's exterior capture showed the body, mirrors, wheels and front plate in place. Its right-hand driver camera loaded. The donor's existing underbody mesh warnings for the intercooler and transmission still appeared in the log.

## Full-lock turning circle

BeamNG 0.40.6.0, Small Grid, dry and level. The 2025 UK preset drove more than 450° of heading change at each lock, averaging about 9.5 km/h. After the steering settled at 455.4°, the test sampled the front tyre shoulders in world coordinates. A least-squares circle fit to each shoulder's path gave the outer front tyre's swept diameter. Hyundai's reference is 11.6 m kerb to kerb. [Hyundai UK technical data](https://www.hyundai.news/newsroom/dam/uk/press-kits/hyundai-uk-santa-fe-technical-specifications-0824.pdf)

| Full lock | Before calibration | Calibrated repeats |
| --- | ---: | ---: |
| Left | 11.93 m | 11.60 m, 11.60 m |
| Right | 12.04 m | 11.60 m, 11.60 m |

The rack travels 7.1% farther at left lock and 9.3% farther at right lock than the previous 0.14 travel factor. Separate limits compensate for the donor linkage's directional difference. The wheel reaches 455.4° each way. The wheel-path radius had a standard deviation of 17-24 mm within each verification lap.

The calibrated rack completed the same two scripted drives on the private Bussage map. The test vehicle covered 74 m on The Hawthorns at up to 13.7 mph and 47 m on Knapp Lane at up to 10.7 mph, reaching the south side of the underpass. BeamNG recorded zero external damage flags during both runs.

## Other checks

| System | Baseline | Repeatable driving check |
| --- | --- | --- |
| Driver steering input | 455.4° each side in the UK steering rack. Hyundai specifies 2.53 turns. | With linear input on the R5, compare physical rim angle to the cockpit wheel at centre, 45°, 90° and 180° in both directions. Check the virtual wheel graphic separately from road-wheel physics. |
| Steering response | Full-lock sweep measured on a flat surface. | Compare the response at 90° and 180° rim input, and under suspension load. These checks help evaluate the movement through the rest of the steering range. |
| Driver view | The live driver camera resolved on the right-hand side. | Set physical seat position and vertical FOV from monitor height and eye distance. Check steering-wheel height, dashboard horizon and mirror positions against the real car. |
| PHEV and sound | The UK preset models a six-speed AWD hybrid with a 13.8 kWh battery. At 15% pedal on a charged stationary test car, petrol ignition was off. At 85% it restarted. | Compare electric pull-away, engine start, steady 30 mph cruise and kickdown with the same state of charge. Record EV, engine rpm, gear, speed and battery power alongside cabin audio. Compare the low-speed pedestrian warning separately from cabin sound. |
| Braking | The controller blends regenerative braking with the donor brakes. | Compare lift-off deceleration, light braking and pedal progression on the same grade, with both a nearly full battery and a partly depleted one. |
| Dimensions and mass | The preset uses 255/45 R20 tyres and seven-seat trim. | Check loaded wheelbase, track, tyre diameter and mass distribution. Use these to interpret steering and ride measurements. |

On a public road, an optional passenger-run recording can provide a normal-trip reference. Closed-course manoeuvres or simulator tests are appropriate for full-lock and repeatable braking measurements. Hyundai's UK specifications are the reference for manufacturer targets. [UK technical data](https://www.hyundai.news/newsroom/dam/uk/press-kits/hyundai-uk-santa-fe-technical-specifications-0824.pdf)
