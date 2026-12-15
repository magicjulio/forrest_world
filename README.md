# Traumwald

[Den Wald im Browser erkunden](https://magicjulio.github.io/forrest_world/)

Aus einer Forest-CSV entsteht ein begehbarer 3D-Wald. Wie oft eine Pflanze wächst, hängt von der Anzahl ihrer Sitzungen und ihrer Höhe ab. Auch seltene Arten haben einen festen Fundort. Im Waldbuch kannst du ein Ziel für den Kompass auswählen.

## Steuerung

| Aktion | Computer | Smartphone und Tablet |
| --- | --- | --- |
| Gehen | WASD | Stick links ziehen |
| Sprinten | Umschalt halten | Über den Rand des Sticks ziehen |
| Umsehen | Maus | Rechts wischen |
| Waldbuch | B | Buch oben links |
| Zum Eingang | H | Haus oben rechts |
| Pause | Esc | Pause oben rechts |

## Eigene Sammlung

Mit **CSV laden** kannst du einen Forest-Export mit der Spalte `Tree Type` auswählen. Die Datei wird nur im Browser gelesen. Die öffentliche Startsammlung `Wald.csv` enthält ausschließlich alphabetisch sortierte Pflanzennamen. Jede Zeile entspricht einer Sitzung.

## Lokal starten

Mit Python ab 3.9 im Projektordner ausführen.

```sh
python3 traumwald.py
```

Der Server öffnet den Wald im Browser. Falls du eine eigene `Plants_of_Julius.csv` im Projektordner ablegst, hat diese lokal Vorrang. Git ignoriert persönliche CSV-Dateien. Neue GLB-Dateien unter `Modelle/` erkennt der lokale Server automatisch. [Mehr zu Größen, Verteilung und Dateiformaten](TRAUMWALD.md)

## GitHub Pages

Bei jedem Push auf `main` prüft GitHub Actions die Verteilung und erstellt mit `python3 web_build.py` die statische Website in einem frischen Verzeichnis `_site/`. Das Modellverzeichnis wird dabei automatisch indexiert. Die Website benötigt WebGL 2. Three.js und die Schriften liegen mit ihren Lizenztexten in `wald/vendor/`.
