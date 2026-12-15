# Forest-Bäume in Blender

1. **Vorlage holen.** In `pflanzen.json` den exakten Namen suchen und die lokale `webp` für Phase 4 öffnen. Am 480-Pixel-Bild Stammhöhe, Kronenbreite und markante Lücken ablesen. 100 Pixel entsprechen hier etwa einer Blender-Einheit.
2. **Form zuerst.** Orthografische Kamera mit Breite 4,8 verwenden. Stamm auf Z = 0 setzen, Äste und große Kronengruppen räumlich verteilen. Die Rückseite aus der Vorderansicht ableiten.
3. **Details gezielt setzen.** In `baumwerk/bauen.py` zeigen `tube` die Äste, `maple` gezackte Blätter, `crystal` Eiskristalle und `petal` Blüten. Geometrie je Pflanzenteil bündeln und den Zufallsstartwert konstant halten.
4. **Schnell prüfen.** Im Projektordner erzeugt `bash baumwerk/start.sh 1` den Wishing Tree, öffnet ihn erneut, prüft die Meshes und rendert zwei Ansichten. 0 steht für Maple, 2 für Wisteria. Nur die jeweiligen Entwürfe in `baumwerk/entwurf/` werden ersetzt.
5. **Vergleichen.** Vorderansicht neben die Vorlage legen. Erst Umriss und Lücken korrigieren, dann Farben und Licht. Rückseite auf schwebende Teile und schiefe Wurzeln prüfen. Erst danach die fertige `.blend` nach `Modelle/` kopieren.

**Weitere Arten.** Als Beispiele dienen `baumwerk/himmel.py` (Wolken und Zeder), `blueten.py` (Blüten und Fächerblätter), `tropen.py` (Palme und Baobab), `wald.py` (Kuckucksuhr und Waldgeist) und `frucht.py` (Früchte und Eukalyptus). Diese Skripte schreiben direkt nach `Modelle/`. Zum Testen zuerst einen eigenen Ausgabeordner wählen.

**3D-Vorschau.** Je Baum `Modelle/<Tree Type>.blend` und die gleichnamige GLB mit `export_normals=True` speichern. Dann `python3 .baumwerk/makeviewer.py` ausführen. Die eigenständige `Modelle/Vorschau.html` erkennt alle Paare aus der Sammlung automatisch. In Firefox drehen, zoomen und mit der Vorlage vergleichen. Die bisherige `Demo.html` bleibt erhalten.

**Maßstab für die Waldwelt.** Bei neuen Modellen entspricht eine Blender-Einheit einem Meter. Die Zielhöhe in Metern steht unter dem exakten Artnamen in `tree_sizes.json`. Bei neuen Arten dort eine passende Höhe ergänzen und bei Fantasiemotiven ein vergleichbares natürliches Vorbild nehmen. Skalierung vor dem Export anwenden und die Standfläche auf Z = 0 setzen. Die ersten 18 Modelle wurden für die Galerie dimensioniert und haben noch keinen gemeinsamen realen Maßstab.
