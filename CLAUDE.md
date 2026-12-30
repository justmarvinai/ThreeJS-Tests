# Vitrine

Bibliothek für Three.js-Modelle eines künftigen Spiels: Charaktere, Monster und Props mit Animationen, Licht und Effekten. Die Website zeigt sie im Browser, läuft statisch auf Vercel (Hobby) und wächst mit jedem neuen Bild.

**Antworte auf Deutsch.** Texte auf der Website sind deutsch, Code und Kommentare englisch.

## Auftrag

Ziel ist ein **Hero Collector wie Raid: Shadow Legends**, komplett in Low-Poly: sehr viele verschiedene Helden, die zusammen wie eine Welt wirken (Stil von Moosgolem und Kestrel Guard). Ein Held braucht: Idle, Walk, auf den Gegner zulaufen, Hit, Death und seine Fähigkeiten (legendär: vier). Oft kommt ein Bild, manchmal soll das ganze Konzept hier entstehen.

Der Nutzer schickt Bilder (meist aus ChatGPT; Figuren in A- oder T-Pose, Props normal). **Alles ist Low-Poly**, weil das geplante Spiel Low-Poly ist: Modelle und Effekte. Daraus entsteht ein komplettes Modell: modelliert, geriggt, animiert, mit Effekten. Maßstab ist das Bild: Er erwartet es 1:1. Nichts dazuerfinden, nichts vereinfachen. Dazu maximales Detail, starkes Licht und starke VFX. Wie modelliert wird, ist frei.

## Von einem Bild zum fertigen Modell

1. **Bild ablegen:** `library/assets/<id>/reference/front.png` (id: klein, a-z, 0-9, Bindestrich). Weitere Ansichten als `side.png`, `back.png`, `sheet.png`. In `asset.json` unter `references` eintragen.
2. **Bild genau lesen:** Proportionen in Köpfen, Silhouette, jedes Einzelteil, Materialien, Farbwerte (Pixel messen, nicht schätzen), Asymmetrien, Details an Rändern. Liste der Teile anlegen, bevor Code entsteht.
3. **Stil bestimmen:** passt ein Eintrag in `library/styles/`? Sonst neuen Stil anlegen. Stile mit Status `favorit` sind gesetzt: Regeln und Palette übernehmen. `verworfen` nicht wieder verwenden.
4. **`build.py` schreiben.** Vorlagen: `kestrel-guard` (Mensch, Rüstung, Stoff, Hände, Schwert), `nocthar` (eigener Entwurf, Stangenwaffe, Magie, schwebende Teile, Umhang; nutzt den Kampfbaukasten `forge/kit/fighter.py`), `tolgrim` (eigener Entwurf, schwerer Hammer, Aufbau auf dem Rücken, Glocken und Ketten; nutzt dazu den Rüstungsbaukasten `forge/kit/armor.py`), `valmyra` (Flügel aus Schwertern, die einzeln fliegen; Flug, Riesenschwert), `ondra` (Anker, Mantel, Wasser), `eskil` (Bogen in der linken Hand, Geweih), `imke` (Stab, Bienenschwarm), `jost` (Schild und Forke, einfachster Held) und `moosgolem` (Monster, Steine, Zerfall).
5. **Form prüfen:** `npm run forge -- <id> --draft --sheet` und `npm run compare -- <id> --view front,side,back`. Erst Silhouette, dann Einzelteile (`--part 0,0,1,0.35` zoomt z. B. auf den Kopf). Farben im Licht `studio` oder `arena` vergleichen. Wiederholen, bis Abweichungen nur noch mit Absicht bestehen.
6. **Animieren.** Figuren mindestens: Ruhepose, Idle, Walk, Run (wenn es rennt), Attack, Hit, Death. Dazu, was die Figur besonders macht, bei Kämpfern mehrere Angriffe und ein bis zwei Spezialangriffe. Props: was sie im Spiel tun. Bewegung mit `npm run strip` prüfen, siehe „Animieren“.
7. **Effekte und Licht** in `asset.json` (`vfx`, `events`, `light`, `glow`). Zeitpunkte aus den Animationen ableiten.
8. **Ansehen, nicht annehmen:** `npm run shoot` für jeden Clip an seinen wichtigen Momenten, auch von hinten und nah am Gesicht. `--audit` meldet Teile, die im Boden versinken.
9. **Abschließen:** `npm run forge -- <id>`, `npm run thumbs -- <id>`, `npm run check`, `npm run ui`. Status `review` setzen, committen, pushen.
10. Dem Nutzer Bilder schicken (Vergleich und Szenen) und nach seinem Urteil fragen.

## Seltenheiten

Fünf Stufen, so vom Nutzer festgelegt. Jede Stufe legt sichtbar etwas drauf; ein Held darf nie nach der nächsthöheren aussehen.

| | Gewöhnlich | Ungewöhnlich | Selten | Episch | Legendär |
| --- | --- | --- | --- | --- | --- |
| Fähigkeiten (mit Grundangriff) | 2 | 2 | 3 | 3 bis 4 | 4 |
| Material | Stoff, Leder, Holz, rohes Eisen, geflickt. Kein Gold | dazu Messing und ein gutes Stück | volle Ausrüstung in einer Leitfarbe, silberne oder beinerne Kanten | wertvolles Material, sparsam Gold, etwas Fremdes wächst daran | breite Goldränder überall |
| Leuchten | nichts | ein kleines warmes Licht | Augen und Waffe, eine Farbe | Energiequelle im Körper, zwei Farben | Energiequelle, Zeichen über dem Kopf, viele Lichter |
| Silhouette | Mensch mit Werkzeug | eine Besonderheit | zwei Besonderheiten | groß und asymmetrisch | übergroß, einmalig |
| Höhe | um 1,85 m | um 1,95 m | um 2,2 m | um 2,5 m | ab 2,6 m |
| Effekte | nur Körperliches: Staub, Erde, Splitter | dazu ein Schwarm, Rauch oder Ähnliches | Magie in einer Farbe | zwei Farben, ganze Fläche | Himmel und Boden, eigener Einschlag |
| Größte Fähigkeit | um 2 s | um 2,5 s | um 3 s | 3,5 bis 4,5 s | 5,5 bis 6,5 s |
| Dreiecke | 14 bis 19 Tsd. | 18 bis 24 Tsd. | 23 bis 30 Tsd. | 30 bis 40 Tsd. | 40 bis 52 Tsd. |

Einfach heißt nicht lieblos: Auch ein gewöhnlicher Held hat eine Idee in einem Satz, eigene Bewegungen und saubere Einzelteile. Er hat nur weniger davon.

## Eigene Helden entwerfen

Wenn kein Bild kommt, entsteht das Konzept hier. So lief es bei Nocthar und Tolgrim:

- Erst eine Idee, die man in einem Satz sagen kann („hat einen Mond zerbrochen und trägt die Stücke“), dann alles daraus ableiten: Silhouette, Waffe, Schmuck, Farben, alle vier Fähigkeiten.
- Wie bei Raid: übergroße Schultern, klare Silhouette auch als kleines Bild, ein Zeichen über dem Kopf, eine leuchtende Energiequelle, asymmetrisch. Gesicht als Maske oder Helm, nicht weich oder niedlich.
- Jeder neue Held ist das Gegenteil eines vorhandenen: Nocthar ist schlank, kalt, schwebend, Angriff. Tolgrim ist breit, warm, schwer, Verteidigung. Andere Leitfarbe, andere Kopfform, andere Waffe, anderer Gang.
- Verbindung zur Welt: gleiches Gold, helle breite Kanten, gleiche Metall- und Stoffbehandlung wie beim Ritter, Gestein wie beim Golem.
- Fähigkeiten steigern sich: 1 schneller Angriff ohne Abklingzeit, 2 und 3 mit eigener Mechanik, 4 der große Moment (2 bis 3 Sekunden Aufbau, ein Einschlag, Rückkehr in die Ruhepose). Alle Clips beginnen und enden in der Idle-Pose.
- `hero` in `asset.json` füllen (Titel, Seltenheit, Fraktion, Rolle, Fähigkeiten mit Clip, Text, Abklingzeit). Der Viewer zeigt daraus die Heldenkarte.

## Urteile festhalten

Alles Wissen liegt im Repo, damit jede Sitzung es hat:

- Modell gefällt: `asset.json` → `"status": "approved"`.
- Stil gefällt: `library/styles/<stil>.json` → `"status": "favorit"` und in `verdict` festhalten, **was genau** gefällt, möglichst in den Worten des Nutzers. Neue Erkenntnisse als `rules` ergänzen.
- Stil gefällt nicht: `"status": "verworfen"` mit Grund in `verdict`. Nicht löschen.
- Allgemeine Vorlieben (gilt für alle Stile): unten unter „Vorlieben“ eintragen.

Rückmeldungen aus dem Viewer enden mit `Ansicht: {…}`. Das Objekt passt direkt in `npm run shoot -- <id> --shots '[{…}]'` und stellt den Blick des Nutzers exakt nach. Feedback kann auch als GitHub-Issue ankommen (Titel „Feedback: …“); zu Beginn einer Sitzung offene Issues ansehen.

### Vorlieben

- Maximales Detail, sehr starkes Licht, starke VFX (Auftrag vom Start).
- Reines Low-Poly, weil das Spiel so aussehen wird. Darum sind auch Staub, Funken, Druckwellen und Federn kantige Körper, keine weichen Wolken.
- 1:1 wie auf den Bildern, „sehr, sehr gutes Detail“.
- Animationen sind ihm besonders wichtig: Waffe gut in der Hand, Lauf, Schläge und besondere Attacken „richtig, richtig gut“.
- Abgelehnt und gelöscht: „Fuchsläuferin“ („sieht absolut scheiße aus“). Sie war ohne Vorlage erfunden: niedlich, großer Kopf, weiches Gesicht. Menschen nicht so bauen. Die „Schatztruhe“ wollte er vorerst nicht behalten. Der Moosgolem bleibt.
- Für den Hero Collector soll das Konzept eines Helden auch ganz hier entstehen. Nocthar (Mondbrecher) und Tolgrim (Sturmläuter) sind die ersten beiden Legendären; danach kam ohne Kommentar jeweils der nächste Auftrag, beide Urteile stehen noch aus.
- Dann die fünf Seltenheiten, je ein Held: Jost (gewöhnlich), Imke (ungewöhnlich), Eskil (selten), Ondra (episch), Valmyra (legendär). Vorgabe: Grundangriff plus 1, 1, 2, 2 bis 3, 3 Fähigkeiten, „visually fitting to their rarity“. Urteile stehen aus.
- **Freigegeben:** Kestrel Guard („Perfekt, der ist gut geworden“) und Moosgolem („sieht auch sehr gut aus“). Der Stil „Facetten“ ist damit gesetzt.

## Befehle

| Befehl | Zweck |
| --- | --- |
| `npm run dev` | Website lokal |
| `npm run forge -- <id\|all> [--draft] [--sheet [rest\|clips]] [--audit]` | Blender baut `model.glb` und `model.json`; `--draft` ohne GLB, `--sheet` Kontaktbogen in `.forge/<id>/` |
| `npm run shoot -- <id> --clip Slam --t 1.3 --az 30` | Bild aus der echten Engine; Optionen im Kopf von `tools/shoot.mjs` |
| `… shoot -- <id> --tile 4 --shots '[…]'` | alle Bilder eines Aufrufs auf einem Bogen, `.forge/<id>/look.jpg` (gut zum schnellen Prüfen) |
| `… shoot -- <id> --prefix ordner/ --shots '[…]'` | legt nummerierte Bilder woanders ab, damit zwei Aufrufe nebeneinander laufen können |
| `npm run strip -- <id> --clip Walk,Slash --n 8 --az=90 [--from --to --light studio --full]` | Bildstreifen eines Clips, um Bewegung zu beurteilen (1 bis 2 Sekunden pro Bild; negative Winkel als `--az=-20`) |
| `npm run compare -- <id> [--view front,side] [--ref bild.png] [--part x,y,w,h]` | Modell neben der Vorlage, Umriss über der Vorlage, Deckung in Prozent (`--crop` schneidet eine Figur aus einem Bogen) |
| `npm run thumbs -- <id\|all>` | `thumb.webp` und `turntable.webp` für die Bibliothek |
| `npm run check` | Typen, Tests, Build |
| `npm run ui [-- desktop\|phone]` | klickt sich durch die gebaute Seite, Bilder in `.forge/ui/` (vorher `npm run build`) |

Neue Umgebung ohne `.venv`: `python3 -m venv .venv && .venv/bin/pip install -r forge/requirements.txt` (Python 3.13, installiert Blender als Modul, belegt rund 1,1 GB).

## Aufbau

```
library/assets/<id>/   asset.json (von Hand), build.py, reference/, erzeugt: model.glb, model.json, *.webp
library/styles/        ein JSON pro Stil: Palette, Regeln, Status, Urteil
forge/kit/             Baukasten für Blender: geo (Formen), rig, anim, fighter (Kämpfer mit Waffe), armor (Platten, Goldränder, Panzerarm, Glocken), parts (Werkstatt: Ketten, Stiele, Stiefel, Fell, Nähte, Beutel), export (AO, GLB), preview
src/engine/            Bühne ohne React, für das Spiel wiederverwendbar: Stage, Model, materials, lights, looks, post, vfx/
src/catalog/           liest library/ per import.meta.glob ein; neue Ordner erscheinen automatisch
src/ui/                Bibliothek, Viewer, Feedback
tools/                 Befehle von oben
```

Neue Materialien: `forge/kit/export.py` (`MATERIALS`) **und** `src/engine/materials.ts` (`recipes`). Neue Effekte: `src/catalog/types.ts` und `src/engine/vfx/` (`arcane.ts` hat Magie: Schwerkraftkugel, Lichtsäule, Kristalle, Bodenrisse, Siegel, Geschosse, Lichtblitz; `sound.ts` hat Klangringe `toll`, den Glockenschild `dome` und den Schmelzriss `rift`; `dawn.ts` hat Lichtstrahlen `rays`, Geisterschwerter `host`, den Lichtwall `ward` und die Lichtspur eines Wurfs `streak`; `swarm.ts` hat den Bienenschwarm `swarm` und Rauch (`smoke` dauernd, `puff` als Stoß), `hunt.ts` den Geisterhirsch `stag` und Dornenranken `thorns`, `sea.ts` die Flutwelle `wave`, Gischt `splash` und die Schutzblase `bubble`, `straw.ts` fliegendes Stroh und Gras `straw`).

## Animieren (Lehren aus Kestrel Guard)

- Eine Pose ist ein Wörterbuch aus Kanälen (Hüfte, Füße, Faust, Klinge, Blick …), eine Animation ein `Score` mit Schlüsseln pro Kanal. `flow` hält das Tempo durch die Schlüssel, `rest=True` lässt eine Pose stehen. So bleiben Ausholen, Schlag und Nachschwung getrennt einstellbar.
- Die Waffe führt: erst Griffpunkt und Klingenrichtung festlegen, dann greifen beide Hände per IK zu. Die Schneide folgt der Schwungrichtung (`lead_with_edge`), die Faust dreht sich ruhig um den Griff (`steady_fists`).
- `CHECK=1 npm run forge -- kestrel-guard` meldet Hände, die den Griff verlieren, geknickte Handgelenke und Sprünge zwischen zwei Bildern. `CLIPS=Walk,Slash` baut nur diese Clips.
- Fußziele zählen relativ zur Wurzel, deren Höhe nicht noch einmal addieren.
- Stoff und lose Platten sind Federn (`Spring`); `avoid` hält sie von den Beinen fern, `under` unter den Platten darüber, `floor` vom Boden.
- Gelenke in tiefen Posen von nah ansehen (Knie, Hals, Hüfte): dort klaffen Lücken, die in der Ruhepose niemand sieht. Polster unter Platten legen, Kragen bis in den Helm führen.
- Neue Kämpfer nehmen `Fighter` aus `forge/kit/fighter.py`: Kanäle für Körper, Waffe, freie Hand (`lh`, `lfin`, `lpalm`, `lhand`), aufgesetzte Waffe (`world=1`), losgelassene Waffe (`hold=0`). Was am Körper hängt, folgt in der Funktion `dress`.
- Hält die linke Hand etwas Eigenes (Schild, Bogen, zweites Schwert): Knochen `Offhand`, Kanäle `own=1`, `lat`, `lblade`, `ledge`. `F.apose()` baut die Ruhepose, `F.free()` setzt fliegende oder abgestellte Dinge in die Welt.
- Führt die Klinge nach links am Körper vorbei, kreuzen die Arme: die untere Hand am Schaft nachrücken lassen (`gap` kleiner), sonst verliert sie den Griff.
- Umhang: `Spring` mit `sail` fängt den Fahrtwind des Clips (`wind=` am Clip), `bend` verhindert Knicke, `lay` breitet ihn am Boden aus. Im Tod drückt Wind nach unten ihn auf den Körper.
- Beim Sturz tragen nur Körperteile (`ground=True`, `loose=("Weapon", …)`), sonst hebt eine liegende Waffe die ganze Figur an. Liegend die Füße strecken (Fersenhub um 165), kniend bleiben die Zehen flach.
- Schwebende Teile hängen in Weltkoordinaten an einer geglätteten Brustpose (`Champion.clip` in `nocthar`), so ziehen sie weich nach.
- Aufbauten auf dem Rücken (Turm, Banner) brauchen Abstand zum Rücken in jeder Pose: `behind` am Buckel ausrichten, nicht an der Ruhepose, und von hinten ansehen. Schwere Tücher `gravity` 0,8 und `damp` 0,7, sonst stehen sie nach einem Schlag in der Luft.
- Steht die Waffe am Boden (`world=1`) und der Körper geht tief, zeigt der Ellbogen nach hinten (`polr=(-0.3, 0.95, -0.1)`), sonst klappt der Arm um.
- Bewegt ein Clip etwas von Hand, das sonst eine Feder ist (Glocke beim Läuten), die Feder mit `still=("Toll",)` am Clip abschalten.
- Riesige Dinge (Tolgrims große Glocke) liegen winzig im Körper und hängen an Knochen unter `Root`, die sie aufblasen. Bruchstücke fallen in `shatter` auf ihre eigenen Ecken und kippen flach.
- Teile, die einzeln fliegen (Valmyras Schwerter): eigener Knochen je Teil, im Clip `c["each"] = f(sd, i, pos, quat)`; die Funktion gibt Ort, Drehung und Größe in der Welt zurück oder `None`, dann sitzt das Teil an seinem Platz. Rückweg immer mit `homeward`, damit nichts springt.
- Flügel: `wl`/`wr` = (offen 0 bis 1, nach hinten, heben, spreizen). Federn schauen einen Moment zurück (`late`), dadurch rollt der Schlag nach außen durch.
- Steht eine losgelassene Waffe (`hold=0`), `wat`/`wblade`/`wedge` am Anfang **und** am Ende setzen, sonst wandert sie durch `home()` langsam weg.
- Steht im Angriff etwas Großes beim Gegner, es 0,4 m zur rechten Seite des Helden rücken, sonst verdeckt es ihn in der Standardansicht.
- Zeigt das Bild Aktionsposen: unter `references` mit `clip`, `t`, `azimuth` eintragen und die Animation genau durch diese Pose führen (`compare --view datei.webp`).

## Konventionen

- Blender: Z oben, Figur schaut nach -Y, ihre linke Seite ist +X, Meter. In three.js: Y oben, Blick nach +Z. Positionen in `asset.json` sind three.js-Koordinaten.
- Knochennamen wie Mixamo ohne Präfix (`Hips`, `Spine`, `LeftForeArm` …), damit sich Animationen übertragen lassen.
- Füße auf z = 0. Ruhepose heißt `A-Pose` oder `T-Pose` und ist ein eigener Clip.
- Winkel im Kit: positives x neigt aufrechte Teile nach vorn, schwingt hängende nach hinten.
- Farbe sitzt in den Vertices, Verschattung in deren Alphakanal. Keine Bildtexturen im Stil „Facetten“.
- `glow` und `eye` werfen keine gebackene Verschattung; Aufkleber (`decal`, `stroke`) liegen 3 bis 10 mm über der Fläche.
- Flächen müssen nach außen zeigen, sonst sind sie in Echtzeit unsichtbar (`Mesh.outward()`; Blender-Vorschauen verbergen den Fehler). Bei Innenseiten danach bewusst umdrehen.
- `apart=("Weapon",)` in den Optionen von `build.py` verschattet die Waffe für sich, sonst brennt der Schatten der Ruhepose in den Griff. `ao_floor` begrenzt die Verschattung je Material.
- `reach` in `asset.json` (Meter je Clip) lässt die Kamera bei ausladenden Angriffen zurückweichen, `plinth` setzt den Radius des Sockels.
- Oranges Leuchten kippt durch die Tonwertkurve ins Lachsrosa: Glut eher gelb anlegen (`#ffae14`), Effekte in `#ffa61e` bis `#ffb836`. Warme Dauerlichter unter 0,8, sonst wird Eisen braun und Grünspan neongrün.
- Große Flächen aus Wasser, Erde oder Rauch beleuchten lassen (`MeshStandardNodeMaterial`, kaum `emissive`), nur Kanten und kleine Lampen leuchten. Eine leuchtende Welle wird sonst ein weißer Fleck, in dem Facetten und Figur verschwinden.
- Helle Teile (Knochen, Schädel, Elfenbein) brauchen Dauerlichter um 0,2 bis 0,3, sonst überstrahlen sie.
- Lichtblitze (`flash`) sparsam: über etwa 15 in Körpernähe kippt Gold ins Neongelbe.
- `frameWidth` in `asset.json` setzen, wenn die Ruhepose viel breiter ist als die Figur je steht (offene Flügel), sonst steht sie winzig auf der Bühne.
- `frameHeight` in `asset.json` setzen, wenn eine Animation deutlich über die Ruhepose hinausragt (Deckel, Sprung), sonst schneidet die Kamera oben ab.
- Richtwerte: bis 30.000 Dreiecke, bis 2 MB pro Modell; Legendäre dürfen mehr (Nocthar 38.000, Tolgrim 49.500, Valmyra 51.000). Die Tests brechen bei 60.000 und 3 MB ab.

## Stolpersteine

- Shader-Code importiert aus `src/engine/tsl.ts`; die offiziellen Typen lehnen gültige Graphen ab.
- In der Nachbearbeitung gehören `cameraNear`/`cameraFar` zum Vollbild-Quad. Werte der Szenenkamera direkt nehmen.
- Das kopflose Chromium hier verliert WebGPU, sobald etwas auf ein Canvas gezeigt wird. Die Werkzeuge rendern darum in ein Target (`src/capture.ts`); UI-Tests laufen mit `?webgl`. Weitere URL-Schalter im Viewer: `?quality=spar`, `?clip=`, `?look=`, `?light=`.
- Bilder entstehen hier per Software-Rendering, 5 bis 10 Sekunden pro Bild. Mehrere Aufnahmen in einen `--shots`-Aufruf legen, verschiedene Modelle parallel starten.
- In `geo.py` muss `import bpy` vor `bmesh` stehen.
