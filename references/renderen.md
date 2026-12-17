# Een scène maken

Kopieer [de voorbeeldscène](../examples/scene.json) naar je eigen werkmap en pas het JSON-bestand aan. Elk object in `shots` is één shot. Geef de montage een nieuwe uitvoermap per opdracht.

| Veld | Werking |
| --- | --- |
| `camera` | `wide` toont kantoor en bureau. `medium` legt de nadruk op het gebaar, `close` op het gezicht, `screen` op het laptopscherm. |
| `look` | `lens` kijkt naar de kijker. `screen` kijkt naar de laptop. |
| `gesture` | `down`, `open`, `point` of `type`. |
| `mood` | `dry`, `proud`, `doubt` of `surprise`. |
| `screen` | Korte laptoptekst. Gebruik `\n` voor een extra regel. De laatste schermtekst blijft staan. |
| `text`, `audio` | De exacte gesproken regel en het pad naar een lokale opname. Laat beide weg voor stille shots. De montage gebruikt de lengte van de opname. |
| `lead`, `hold` | Seconden rust voor en na de opname. Met alleen `hold` bepaal je de duur van een stil shot. |
| `nl` | Ondertitel bij dialoog of schermtekst. |
| `mouth` | Optionele mondstanden als paren `[pose, mondstand]` tijdens de opname. |
| `ping` | Zet op `true` voor een korte computertoon aan het begin van het shot. |

Audiopaden lopen vanaf het JSON-bestand. Voeg bijvoorbeeld aan een shot `"text": "Clear my schedule.", "audio": "agenda.wav", "nl": "Maak mijn agenda leeg."` toe. De automatische mondstanden zijn een eerste inschatting uit het geluid. Controleer ze in beeld. Voor handmatige correcties begint pose 0 waar de opname na `lead` start. Reken met `round(12 * seconden)`. Beschikbare standen zijn `rest`, `grin`, `hm`, `m`, `a`, `e`, `u`, `o`, `f`, `d` en `oh`. Gebruik `m` voor M/B/P en `f` voor F/V.

## Rendercommando's

Voer de commando's uit vanuit de repository met de omgeving uit de [README](../README.md).

```sh
.venv/bin/python scripts/maak.py examples/scene.json output/plan --plan
.venv/bin/python scripts/maak.py examples/scene.json output/stills --preview --stills 0 7 22
.venv/bin/python scripts/maak.py examples/scene.json output/preview --preview
.venv/bin/python scripts/maak.py examples/scene.json output/definitief
```

Met `--plan` krijg je `tijdlijn.json`, de mix en de SRT. Kies voor `--stills` posenummers uit de tijdlijn. De preview is 768 × 432. De standaardexport is 1920 × 1080. Beide gebruiken 24 fps, H.264 en AAC. De montage spiegelt de ruwe Blender-beelden eenmaal zodat de uiteindelijke compositie en teksten kloppen.

## Eindkaart en muziek

Voeg optioneel een object `outro` toe naast `shots`. Geef precies twee korte regels in `lines`. `duration` staat in seconden en is standaard 3,75. Optioneel kun je eigen beeldmateriaal via `background` en een kort adres via `website` opgeven. Gebruik voor het achtergrondbeeld 16:9 en houd de rechterhelft vrij voor de tekst.

Voor eigen achtergrondmuziek geef je naast `shots` een object op zoals `"music": {"file": "muziek.mp3", "credit": "Muziekcredit.txt", "start": 0.0, "gain": 0.38}`. Gebruik opnames waarvoor je de juiste toestemming hebt. De mix verlaagt de muziek tijdens spraak en neemt de opgegeven credit op in de metadata.

## De pop aanpassen

In `pop.py` staan het hoofd, de mondvormen, het pak en de armen. In `decor.py` staan het kantoor en de laptop. In `scene.py` staan de camera's, timing, blikrichting en gebaren. Maak een projectkopie als je het decor of de handelingen wilt aanpassen. Via `TRUMP_BLENDER` kun je optioneel een ander Python-uitvoerbaar bestand met `bpy` 4.5.3 instellen.
