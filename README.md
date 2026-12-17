# Trump Claymation Skill

Maak je eigen stop-motionparodie met deze Donald Trump-kleifiguur. Python bouwt de pop, het kantoor, de belichting en de poses op in Blender. De scène rendert twaalf kleiposes per seconde en monteert ze tot een MP4 op 24 beelden per seconde.

## Geef de repository aan je agent

Kopieer dit bericht en voeg je eigen onderwerp toe.

> Open https://github.com/robbertvanempel/trump-claymation-skill en lees `SKILL.md`. Render de voorbeeldscène en maak daarna met dezelfde Blender-pop een nieuwe kleiparodie over [onderwerp].

De agent heeft een terminal met Python en FFmpeg nodig om zelf te kunnen renderen. [Instructies voor de agent](SKILL.md)

## Render het voorbeeld

Installeer Python 3.11 en zet FFmpeg met de `libx264`-encoder op je zoekpad. Voer de commando's hieronder uit in de gekloonde repository.

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/maak.py examples/scene.json output/voorbeeld --preview
```

Op Windows met PowerShell zijn de Python-opdrachten `py -3.11 -m venv .venv` en daarna `.\.venv\Scripts\python.exe` in plaats van `.venv/bin/python`.

Open `output/voorbeeld/film.mp4` of `film-NL.mp4` met Nederlandse ondertitels. Het voorbeeld is stil. Bij een eigen scène kun je lokale audio per zin toevoegen. [Een eigen scène schrijven](references/renderen.md)

Deze repository is beschikbaar onder de [MIT-licentie](LICENSE).
