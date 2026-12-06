# Vehicle validation

| System | Baseline | Repeatable driving check |
| --- | --- | --- |
| Driver steering input | 455.4° each side in the UK steering rack. Hyundai specifies 2.53 turns. | With linear input on the R5, compare physical rim angle to the cockpit wheel at centre, 45°, 90° and 180° in both directions. Check the virtual wheel graphic separately from road-wheel physics. |
| Turning geometry | Hyundai lists 11.6 m turning diameter. In a static BeamNG test, 455.4° of rim travel produced roughly 35–37° at the front wheels. | Drive slowly on a flat surface at full lock in both directions. Fit a circle to the outer tyre's path over a complete lap. Then compare the response to 90° and 180° rim input. A stationary wheel angle alone cannot establish kerb-to-kerb diameter. |
| Driver view | The live driver camera resolved on the right-hand side. | Set physical seat position and vertical FOV from monitor height and eye distance. Check steering-wheel height, dashboard horizon and mirror positions against the real car. |
| PHEV and sound | The UK preset models a six-speed AWD hybrid with a 13.8 kWh battery. At 15% pedal on a charged stationary test car, petrol ignition was off. At 85% it restarted. | Compare electric pull-away, engine start, steady 30 mph cruise and kickdown with the same state of charge. Record EV, engine rpm, gear, speed and battery power alongside cabin audio. Compare the low-speed pedestrian warning separately from cabin sound. |
| Braking | The controller blends regenerative braking with the donor brakes. | Compare lift-off deceleration, light braking and pedal progression on the same grade, with both a nearly full battery and a partly depleted one. |
| Dimensions and mass | The preset uses 255/45 R20 tyres and seven-seat trim. | Check loaded wheelbase, track, tyre diameter and mass distribution. Use these to interpret steering and ride measurements. |

On a public road, an optional passenger-run recording can provide a normal-trip reference. Closed-course manoeuvres or simulator tests are appropriate for full-lock and repeatable braking measurements. Hyundai's UK specifications are the reference for manufacturer targets. [UK technical data](https://www.hyundai.news/newsroom/dam/uk/press-kits/hyundai-uk-santa-fe-technical-specifications-0824.pdf)

