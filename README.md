# Santa Fe UK Premium PHEV for BeamNG.drive

![Terracotta Orange Santa Fe UK project illustration](previews/uk-premium.jpg)

Build a right-hand-drive UK Premium configuration of the 2024 Santa Fe. The preset includes a driver-seat camera, mph instruments, Terracotta Orange paint, white front and yellow rear plates, a six-speed automatic, AWD and a simulated 13.8 kWh plug-in hybrid. The engine, control strategy and colour are approximations.

## Build and install

1. Obtain the KWS 2024 Santa Fe vehicle archive containing `vehicles/santafek/`. Install that ZIP as a BeamNG mod.
2. Download the source release and extract it. Install Python 3.10 or later, Pillow and Node.js 22 or later.
3. From the extracted directory, run the commands below, substituting your local paths. The builder creates a second ZIP.
4. Place the second ZIP in the current BeamNG user folder's `mods` directory. Enable both archives in Mod Manager, open the Santa Fe in the vehicle selector and choose **UK Premium PHEV 4WD**. Switch to **Driver** for the right-hand seat.

```powershell
python -m pip install Pillow
python build.py "C:\Downloads\santa-fe-2024.zip" "C:\Program Files (x86)\Steam\steamapps\common\BeamNG.drive" "santa-fe-uk-phev.zip" --plate "AB24 CDE"
```

The plate argument accepts a current-format UK registration. Drivers can choose their own locally. The cabin display uses mph. For the game's own UI select the British unit preset. Hyundai quotes 2.53 steering-wheel turns lock to lock and an 11.6 m turning circle. The preset defines 455.4° each side of centre. Road-wheel geometry and the real vehicle's sound need independent validation.

Original project code and illustration are MIT licensed. The conversion reads the third-party vehicle and stock transmission on your machine. See [credits and redistribution](THIRD_PARTY.md) and [Hyundai UK technical data](https://www.hyundai.news/newsroom/dam/uk/press-kits/hyundai-uk-santa-fe-technical-specifications-0824.pdf).

## Develop

Run `python -m unittest discover -s tests -v` for the UK plate checks. With Lua 5.1 available, run `lua tests/hybrid.lua` to exercise EV drive, regenerative braking, petrol start and return to EV. GitHub Actions also checks both Node.js generators. See the [vehicle validation guide](VALIDATION.md) for the repeatable in-game checks.

