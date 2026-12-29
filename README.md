# Vitrine

3D-Bibliothek für ein künftiges Three.js-Spiel: Charaktere, Monster und Props mit Animationen, Licht und Effekten.

## Auf Vercel veröffentlichen

1. [vercel.com/new](https://vercel.com/new) öffnen und dieses Repository importieren.
2. Nichts umstellen, „Deploy“ klicken. Framework, Build und Weiterleitungen stehen in `vercel.json`.

Danach veröffentlicht Vercel jeden Push automatisch. Die Seite ist rein statisch und kommt mit dem Hobby-Plan aus.

## Lokal starten

```bash
npm install
```

```bash
npm run dev
```

Node 22 oder neuer. Modelle neu bauen braucht zusätzlich Python 3.13, siehe `CLAUDE.md`.

## Bedienung im Viewer

| Taste | Wirkung |
| --- | --- |
| Leertaste | Anhalten, weiterspielen |
| ← → | Ein Bild zurück oder vor |
| 1 bis 9 | Animation wählen |
| F | Kamera zurücksetzen |
| R | Langsam drehen |
| H | Bedienung ausblenden |

## Technik

Three.js mit WebGPU (Ersatz: WebGL2), React, TypeScript, Vite. Modelle entstehen als Python-Code in Blender und werden als komprimierte GLB-Dateien ausgeliefert.
