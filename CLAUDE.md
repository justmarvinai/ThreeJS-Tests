# Vitrine

Bibliothek für Three.js-Modelle eines künftigen Spiels: Charaktere, Monster und Props mit Animationen, Licht und Effekten. Die Website zeigt sie im Browser, läuft statisch auf Vercel (Hobby) und wächst mit jedem neuen Bild.

**Antworte auf Deutsch.** Texte auf der Website sind deutsch, Code und Kommentare englisch.

## Auftrag

Der Nutzer schickt Bilder (meist aus ChatGPT, meist Low-Poly; Figuren in A- oder T-Pose, Props normal). Daraus entsteht ein komplettes Modell: modelliert, geriggt, animiert, mit Effekten. Maßstab ist das Bild. So nah wie möglich daran, mit maximalem Detail, starkem Licht und starken VFX. Wie modelliert wird, ist frei.

## Von einem Bild zum fertigen Modell

1. **Bild ablegen:** `library/assets/<id>/reference/front.png` (id: klein, a-z, 0-9, Bindestrich). Weitere Ansichten als `side.png`, `back.png`, `sheet.png`. In `asset.json` unter `references` eintragen.
2. **Bild genau lesen:** Proportionen in Köpfen, Silhouette, jedes Einzelteil, Materialien, Farbwerte (Pixel messen, nicht schätzen), Asymmetrien, Details an Rändern. Liste der Teile anlegen, bevor Code entsteht.
3. **Stil bestimmen:** passt ein Eintrag in `library/styles/`? Sonst neuen Stil anlegen. Stile mit Status `favorit` sind gesetzt: Regeln und Palette übernehmen. `verworfen` nicht wieder verwenden.
4. **`build.py` schreiben.** Die vorhandenen drei sind die Vorlagen: `moosgolem` (Monster, Steine, Zerfall), `fuchslaeuferin` (Mensch, Gesicht, Kleidung, Waffe), `schatztruhe` (Prop mit Klappe und Münzen).
5. **Form prüfen:** `npm run forge -- <id> --draft --sheet` und `npm run compare -- <id>`. Erst Silhouette, dann Einzelteile (`--part 0,0,1,0.35` zoomt z. B. auf den Kopf). Wiederholen, bis Abweichungen nur noch mit Absicht bestehen.
6. **Animieren.** Figuren mindestens: Ruhepose, Idle, Walk, Run (wenn es rennt), Attack, Hit, Death. Dazu, was die Figur besonders macht. Props: was sie im Spiel tun.
7. **Effekte und Licht** in `asset.json` (`vfx`, `events`, `light`, `glow`). Zeitpunkte aus den Animationen ableiten.
8. **Ansehen, nicht annehmen:** `npm run shoot` für jeden Clip an seinen wichtigen Momenten, auch von hinten und nah am Gesicht. `--audit` meldet Teile, die im Boden versinken.
9. **Abschließen:** `npm run forge -- <id>`, `npm run thumbs -- <id>`, `npm run check`, `npm run ui`. Status `review` setzen, committen, pushen.
10. Dem Nutzer Bilder schicken (Vergleich und Szenen) und nach seinem Urteil fragen.

## Urteile festhalten

Alles Wissen liegt im Repo, damit jede Sitzung es hat:

- Modell gefällt: `asset.json` → `"status": "approved"`.
- Stil gefällt: `library/styles/<stil>.json` → `"status": "favorit"` und in `verdict` festhalten, **was genau** gefällt, möglichst in den Worten des Nutzers. Neue Erkenntnisse als `rules` ergänzen.
- Stil gefällt nicht: `"status": "verworfen"` mit Grund in `verdict`. Nicht löschen.
- Allgemeine Vorlieben (gilt für alle Stile): unten unter „Vorlieben“ eintragen.

Rückmeldungen aus dem Viewer enden mit `Ansicht: {…}`. Das Objekt passt direkt in `npm run shoot -- <id> --shots '[{…}]'` und stellt den Blick des Nutzers exakt nach. Feedback kann auch als GitHub-Issue ankommen (Titel „Feedback: …“); zu Beginn einer Sitzung offene Issues ansehen.

### Vorlieben

- Maximales Detail, sehr starkes Licht, starke VFX (Auftrag vom Start).
- Noch kein Urteil zum Stil „Facetten“ und den drei Pilotmodellen.

## Befehle

| Befehl | Zweck |
| --- | --- |
| `npm run dev` | Website lokal |
| `npm run forge -- <id\|all> [--draft] [--sheet [rest\|clips]] [--audit]` | Blender baut `model.glb` und `model.json`; `--draft` ohne GLB, `--sheet` Kontaktbogen in `.forge/<id>/` |
| `npm run shoot -- <id> --clip Slam --t 1.3 --az 30` | Bild aus der echten Engine; Optionen im Kopf von `tools/shoot.mjs` |
| `npm run compare -- <id> [--ref bild.png] [--part x,y,w,h]` | Modell neben der Vorlage, Umriss über der Vorlage, Deckung in Prozent (`--crop` schneidet eine Figur aus einem Bogen) |
| `npm run thumbs -- <id\|all>` | `thumb.webp` und `turntable.webp` für die Bibliothek |
| `npm run check` | Typen, Tests, Build |
| `npm run ui [-- desktop\|phone]` | klickt sich durch die gebaute Seite, Bilder in `.forge/ui/` (vorher `npm run build`) |

Neue Umgebung ohne `.venv`: `python3 -m venv .venv && .venv/bin/pip install -r forge/requirements.txt` (Python 3.13, installiert Blender als Modul, belegt rund 1,1 GB).

## Aufbau

```
library/assets/<id>/   asset.json (von Hand), build.py, reference/, erzeugt: model.glb, model.json, *.webp
library/styles/        ein JSON pro Stil: Palette, Regeln, Status, Urteil
forge/kit/             Baukasten für Blender: geo (Formen), rig, anim, export (AO, GLB), preview
src/engine/            Bühne ohne React, für das Spiel wiederverwendbar: Stage, Model, materials, lights, looks, post, vfx/
src/catalog/           liest library/ per import.meta.glob ein; neue Ordner erscheinen automatisch
src/ui/                Bibliothek, Viewer, Feedback
tools/                 Befehle von oben
```

Neue Materialien: `forge/kit/export.py` (`MATERIALS`) **und** `src/engine/materials.ts` (`recipes`). Neue Effekte: `src/catalog/types.ts` und `src/engine/vfx/`.

## Konventionen

- Blender: Z oben, Figur schaut nach -Y, ihre linke Seite ist +X, Meter. In three.js: Y oben, Blick nach +Z. Positionen in `asset.json` sind three.js-Koordinaten.
- Knochennamen wie Mixamo ohne Präfix (`Hips`, `Spine`, `LeftForeArm` …), damit sich Animationen übertragen lassen.
- Füße auf z = 0. Ruhepose heißt `A-Pose` oder `T-Pose` und ist ein eigener Clip.
- Winkel im Kit: positives x neigt aufrechte Teile nach vorn, schwingt hängende nach hinten.
- Farbe sitzt in den Vertices, Verschattung in deren Alphakanal. Keine Bildtexturen im Stil „Facetten“.
- `glow` und `eye` werfen keine gebackene Verschattung; Aufkleber (`decal`, `stroke`) liegen 3 bis 10 mm über der Fläche.
- Flächen müssen nach außen zeigen, sonst sind sie in Echtzeit unsichtbar (`Mesh.outward()`; Blender-Vorschauen verbergen den Fehler). Bei Innenseiten danach bewusst umdrehen.
- `frameHeight` in `asset.json` setzen, wenn eine Animation deutlich über die Ruhepose hinausragt (Truhendeckel, Sprung), sonst schneidet die Kamera oben ab.
- Richtwerte: bis 25.000 Dreiecke, bis 1,5 MB pro Modell. Die Tests brechen bei 60.000 und 3 MB ab.

## Stolpersteine

- Shader-Code importiert aus `src/engine/tsl.ts`; die offiziellen Typen lehnen gültige Graphen ab.
- In der Nachbearbeitung gehören `cameraNear`/`cameraFar` zum Vollbild-Quad. Werte der Szenenkamera direkt nehmen.
- Das kopflose Chromium hier verliert WebGPU, sobald etwas auf ein Canvas gezeigt wird. Die Werkzeuge rendern darum in ein Target (`src/capture.ts`); UI-Tests laufen mit `?webgl`. Weitere URL-Schalter im Viewer: `?quality=spar`, `?clip=`, `?look=`, `?light=`.
- Bilder entstehen hier per Software-Rendering, 5 bis 10 Sekunden pro Bild. Mehrere Aufnahmen in einen `--shots`-Aufruf legen, verschiedene Modelle parallel starten.
- In `geo.py` muss `import bpy` vor `bmesh` stehen.
