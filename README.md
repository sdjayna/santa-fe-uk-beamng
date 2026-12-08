# 2025 Hyundai SANTA FE Premium Plug-in Hybrid 4WD for BeamNG.drive

![Terracotta Orange Santa Fe UK project illustration](previews/uk-premium.jpg)

Build the UK-market, seven-seat 1.6T 253 PS Premium in Terracotta Orange Solid (ZGE). It has a right-hand driver camera, mph instruments, 4160 × 880 UK plates, six-speed automatic and simulated 13.8 kWh plug-in hybrid. See the [2025 specification](VEHICLE_SPEC.md), [engine identity](ENGINE.md) and [photo brief](PHOTO_BRIEF.md).

The builder fits the body shell and mirrors, their chassis nodes and the 20-inch wheel mounts to the UK model dimensions. The resulting preset has a 1,900 mm shell, 2,206 mm extended mirror span, 1,637 mm front track, 1,647 mm rear track and a 2,815 mm wheelbase. [BeamNG driving and measurement results](VALIDATION.md)

## Build and install

1. Obtain the KWS 2024 Santa Fe vehicle archive containing `vehicles/santafek/`. Install that ZIP as a BeamNG mod.
2. Download the source release and extract it. Install Python 3.10 or later and Node.js 22 or later. Pillow and NumPy are pinned in `requirements.txt`.
3. From the extracted directory, run the commands below, substituting your local paths. The builder creates a second ZIP.
4. Place the second ZIP in the current BeamNG user folder's `mods` directory. Enable both archives. Open the Santa Fe and choose **Premium 1.6T 253 PS Plug-in Hybrid 4WD 6AT (7 seats, UK, 2025)**. Select **Driver** for the right-hand seat.

```powershell
python -m pip install -r requirements.txt
python build.py "C:\Downloads\santa-fe-2024.zip" "C:\Program Files (x86)\Steam\steamapps\common\BeamNG.drive" "santa-fe-uk-phev.zip" --plate "AB24 CDE"
```

The plate argument accepts a current-format UK registration. Drivers can choose their own locally. The cabin display uses mph. For the game's own UI select the British unit preset. The rack is calibrated to Hyundai's 2.53 steering-wheel turns and 11.6 m kerb-to-kerb turning circle. [Turning measurements](VALIDATION.md)

Original project code and illustration are MIT licensed. The conversion reads the third-party vehicle and stock transmission on your machine. See [credits and redistribution](THIRD_PARTY.md) and [Hyundai UK technical data, April 2024](https://hyundai.news/newsroom/dam/uk/models/20240418_santa_fe_pricing_specs/hyundai-santa-fe-technical-specs-0424.pdf).

Hyundai UK publishes 265 Nm from 1,500 to 3,500 rpm and a 2,090-2,145 kg kerb mass. The preset adds 185 kg at the body floor for the battery and motor and scales spring and damper rates by 9.6%. The scale implies a 1,927 kg donor mass; with the ballast the preset models 2,112 kg, inside Hyundai's range. The settled in-game mass is still unmeasured.

The plate builder downloads the prescribed UK character chart and verifies its SHA-256. The repository carries the offline chart at `assets/plate-chart.gif`, SHA-256 `bd0f4747acdc41d8304521be1e8bba8ed550550ff1c6a12623488bbe4e3fc64a`, matching the pinned digest. For an offline build, add `--glyph-chart assets/plate-chart.gif`. [Schedule 4 chart](https://www.legislation.gov.uk/uksi/2001/561/images/uksi_20010561_en_021).

For a MOZA R5 Pro, import the [ready-to-use Santa Fe wheelbase preset](presets/2025-santa-fe-uk-r5-pro.mzpreset) in Pit House and set the BeamNG steering binding to 910°. The preset is associated with BeamNG.drive in Pit House 1.4.2.7. With Auto-Load Preset enabled, this association applies to the entire game. To preserve extra parameters from another R5 Pro profile, run `python moza_profile.py original.mzpreset santa-fe.mzpreset` with your own template. The optional preset is tuned for road-car feel.

## Develop

Run `python -m unittest discover -s tests -v` for the Python checks and `node tests/cluster.test.cjs` for the dashboard. With Lua 5.1 available, run `lua tests/hybrid.lua` to exercise EV drive, regenerative braking, petrol start and return to EV. GitHub Actions also checks the Node.js generators. See the [vehicle validation guide](VALIDATION.md) for the repeatable in-game checks.
