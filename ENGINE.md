# G4FT engine identity

This preset represents the 2025 UK Hyundai SANTA FE Premium Plug-in Hybrid: a G4FT 1.6 T-GDi petrol engine with an electric motor and a 13.8 kWh battery. Premium is the standard plug-in trim in the UK range of Premium, Ultimate and Calligraphy. Hyundai UK rated the engine at 160 PS (117.6 kW) at 5,500 rpm and 265 Nm from 1,500 to 3,500 rpm. Combined output is 253 PS (186.1 kW) and 367 Nm. [Hyundai UK technical data, April 2024](https://hyundai.news/newsroom/dam/uk/models/20240418_santa_fe_pricing_specs/hyundai-santa-fe-technical-specs-0424.pdf)

| Attribute | Published reference | Observation date |
| --- | --- | --- |
| Engine family | Smartstream G1.6 T-GDi hybrid, G4FT or G4FU | 6 December 2026 |
| Displacement | 1,598 cc turbocharged inline four | 6 December 2026 |
| Engine output | 160 PS / 117.6 kW at 5,500 rpm, 265 Nm from 1,500 to 3,500 rpm | 6 December 2026 |
| Electric motor | 72 kW and 304 Nm | 6 December 2026 |
| Battery | 13.8 kWh traction battery | 6 December 2026 |
| UK combined output | 253 PS / 186.1 kW and 367 Nm | 6 December 2026 |
| Kerb mass | 2,090-2,145 kg | 6 December 2026 |
| Generic G4FT PHEV rating | 265 PS and 350 Nm combined, 67 kW (91 PS) motor | 6 December 2026 |
| Application | Hyundai Santa Fe MX5 hybrid and plug-in hybrid | 6 December 2026 |

The 253 PS figure is Hyundai UK's calibration for this market. Wikipedia's G4FT section states 265 PS and 350 Nm for the family's plug-in application, with a 67 kW (91 PS) motor. The UK 367 Nm combined figure is Hyundai UK's calibration. The two figures describe different market calibrations, not a discrepancy in this car. [Hyundai Smartstream engine, G4FT section](https://en.wikipedia.org/wiki/Hyundai_Smartstream_engine#G4FT)

## Simulated and approximated

The preset carries the G4FT identity. It does not reproduce the G4FT's internals.

| Attribute | In the preset | Confidence |
| --- | --- | --- |
| Engine block and inertia | ETK 2.0 petrol donor part, relabelled `1.6 T-GDi` | Donor approximation |
| Petrol torque curve | 265 Nm from 1,500 to 3,500 rpm, 204.2 Nm at 5,500 rpm, `maxRPM` 6400 | Interpolated between Hyundai's published plateau and 5,500 rpm point |
| Turbocharging and combustion | The curve carries the turbo engine's delivered torque; the donor wastegate is fully open, so no boost multiplies it | Not modelled |
| Motor assist | 72 kW and 304 Nm limit | Modelled |
| Combined limit | 367 Nm and 186.1 kW | Modelled |
| Battery | 13.8 kWh, starts charged | Modelled |
| Mass ballast | 185 kg at the body floor nodes for the 13.8 kWh pack and motor | Modelled, not measured in game |
| Suspension rates | 9.6% spring and damper scale; the scale implies a 1,927 kg donor mass, so the preset models 2,112 kg with the ballast | Modelled, not measured in game |
| Transmission | Six-speed ratios and 3.648 final drive | Modelled |
| Audio | Donor samples with adjusted gains | Approximation |

Hyundai publishes the 1,500-3,500 rpm plateau and the 5,500 rpm point; seven of the eleven curve points are interpolated between them. The donor substitution is in `src/uk-build.cjs` (`hybridPetrol`) and the wastegate is zeroed in `zeroBoost`. The combined torque limit is in `src/ukmx5HybridCoupler.lua` (`combinedLimit`). Displacement, reciprocating mass and combustion are not simulated; the model reports the G4FT identity through its torque curve, motor limit and configuration name.

## Remaining measurements

Engine inertia, turbo response, fuel consumption, thermal behaviour and real cabin audio need measurement from the car itself. A dyno curve would replace the published petrol curve. Recorded cold start, idle, cruise and kickdown samples would replace the donor audio. The photographic brief sets out the exterior and cabin evidence that needs no instruments.
