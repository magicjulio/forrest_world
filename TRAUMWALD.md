# Traumwald

Im Projektordner mit Python 3.9 oder neuer starten.

```sh
python3 traumwald.py
```

Der lokale Server öffnet die Seite im Standardbrowser. Mit `--no-browser` gibt er nur die Adresse aus. Zum Beenden im Terminal Strg+C drücken. Der Browser benötigt WebGL 2 und sollte die Grafikkarte verwenden. Ein Doppelklick auf die HTML-Datei reicht wegen der lokalen Module und Modelle nicht aus.

## Erkunden

- **WASD** bewegt dich. Mit **Shift** sprintest du.
- Mit der **Maus** siehst du dich um. Falls der Browser den Mauszeiger nicht einfängt, halte die linke Maustaste beim Ziehen gedrückt.
- Nähere dich einem Baum bis auf etwa vier Meter, bei niedrigen Pflanzen bis auf etwa zwei Meter. Das Waldbuch zeigt dann den Namen, die Höhe und die Anzahl der Sitzungen.
- **B** öffnet das Waldbuch. Klicke einen Eintrag an, um den Kompass auf diesen Baum zu richten. Ohne festes Ziel zeigt er zum nächsten bekannten Standort einer unentdeckten Art. Jedes Exemplar zählt für die Entdeckung.
- **H** bringt dich zum Waldeingang zurück. Die Entdeckungen bleiben erhalten.
- **Esc** öffnet das Menü. Hier kannst du den Ton und das Vollbild umschalten oder eine andere CSV laden.

Auf Smartphones und Tablets steuerst du mit dem linken Stick und schaust dich gleichzeitig durch Wischen rechts um. Ziehe für den Sprint über den Rand des Sticks hinaus. Oben findest du das Waldbuch, den Weg zurück zum Eingang und die Pause.

## Wie der Wald wächst

Die Welt hat keinen festen Rand. Während du gehst, entstehen 24 × 24 Meter große Waldstücke um dich herum. Entfernte Abschnitte werden freigegeben. Bei gleicher Sammlung und denselben Höhen findest du beim Zurückgehen dieselben Wege und Pflanzen wieder. In der Ferne werden die 3D-Modelle vereinfacht dargestellt. Beim Näherkommen blenden sie stufenlos zum detaillierten Modell über. Position und Ausrichtung bleiben gleich.

Jede Art aus der Spalte `Tree Type` mit einer gleichnamigen GLB-Datei bekommt einen garantierten Fundort rund um den Eingang. So gehört etwa `Modelle/Wishing Tree.glb` zu `Wishing Tree`. Für weitere Exemplare gilt als Gewicht **Sitzungen der Art geteilt durch ihre Höhe in Metern**. Bei gleicher Höhe kommt eine doppelt so oft gepflanzte Art im Mittel doppelt so oft vor. Bei gleicher Sitzungszahl gilt dasselbe für eine halb so hohe Art. Die Dichte variiert zwischen Wald und Lichtungen. Pflanzen unter zwei Metern wachsen einzeln oder in lockeren, teils gemischten Gruppen. Jede Pflanze hat eine eigene Ausrichtung. Im Waldbuch hat jede Art einen Eintrag. Die WebP-Vorschaubilder stammen aus `pflanzen.json`.

`python3 traumwald.py` ermöglicht die automatische Aktualisierung. Bei sichtbarer Seite prüft der Browser alle 15 Sekunden und bei Rückkehr zum Fenster, ob sich `Modelle/*.glb`, `tree_sizes.json` oder die Standard-CSV geändert haben. Passende neue Modelle und Sitzungen fließen in die Verteilung ein. Dabei können sich einzelne Pflanzenstandorte ändern. Deine Position und die Entdeckungen weiterhin verfügbarer Arten bleiben erhalten.

## CSV wechseln

Die Startansicht nennt die Anzahl der dargestellten Arten und die Gesamtzahl aller CSV-Zeilen mit Baumart, einschließlich nicht dargestellter Arten. Der Erfolg einer Sitzung wird nicht gefiltert. CSV-Dateien können Kommas, Semikolons oder Tabulatoren als Trennzeichen enthalten. Die ausgewählte Datei wird ausschließlich im Browser verarbeitet. Sie ersetzt die Standard-CSV bis zum Neuladen. Bei Änderungen an einer hochgeladenen Datei wähle sie erneut aus. Neue GLB-Dateien werden auch für diese Sammlung erkannt. Ohne passende Art bleibt der bisherige Wald erhalten.

Fortschritt und CSV-Auswahl gelten bis zum Neuladen oder Wechseln der Sammlung. Beim Neuladen verwendet der lokale Server die private `Plants_of_Julius.csv`, sofern sie vorhanden ist. Andernfalls lädt er wie GitHub Pages die auf Pflanzennamen reduzierte `Wald.csv`. Alle Ressourcen sind lokal enthalten, einschließlich Three.js und der Schriften mit Lizenzen in `wald/vendor/`.

## Pflanzenhöhen

In `tree_sizes.json` steht für jeden Namen aus `pflanzen.json` die Gesamthöhe des Modells in Metern. Zum Beispiel bedeutet `"Carnation": 0.65` eine Höhe von 65 cm. Einige niedrige Pflanzen wie Klee sind für die Sicht aus Augenhöhe etwas vergrößert. Die Werte sind Schätzungen für die Waldwelt. Bei Fantasiemotiven orientieren sie sich an der dargestellten Form. Änderungen werden vom lokalen Server automatisch erkannt.

Der Wald skaliert alle drei Achsen gleichmäßig und setzt den tiefsten Punkt auf den Boden. Für neue Arten ohne Eintrag gilt die Höhe der GLB-Datei in Metern. Fehlende Modelle werden weiterhin übersprungen.
