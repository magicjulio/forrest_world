"""Erzeugt die statische Ausgabe aus den für die Website nötigen Dateien."""
import csv
import hashlib
import json
from pathlib import Path
from shutil import copyfile, copytree

root = Path(__file__).resolve().parent
out = root / '_site'


def copy(name):
    target = out / name
    target.parent.mkdir(parents=True, exist_ok=True)
    copyfile(root / name, target)


def revision(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def build():
    with (root / 'Wald.csv').open(encoding='utf-8', newline='') as source:
        rows = csv.reader(source)
        catalog = json.loads((root / 'tree_sizes.json').read_text(encoding='utf-8'))
        if next(rows) != ['Tree Type'] or any(len(row) != 1 or row[0] not in catalog for row in rows):
            raise ValueError('Wald.csv darf ausschließlich bekannte Pflanzennamen enthalten.')

    out.mkdir()
    for name in ('index.html', 'tree_sizes.json', 'Wald.csv'):
        copy(name)
    copytree(root / 'wald', out / 'wald')
    models = {}
    for file in sorted((root / 'Modelle').glob('*.glb')):
        copy(file.relative_to(root))
        models[file.stem] = revision(file)
    if not models:
        raise ValueError('Keine GLB-Dateien gefunden.')
    data = {'models': models, 'static': True, 'default': 'Wald.csv'}
    (out / 'modelle.json').write_text(json.dumps(data), encoding='utf-8')

    plants = json.loads((root / 'pflanzen.json').read_text(encoding='utf-8'))
    images = {}
    for name, entry in plants.items():
        if name in models:
            path = f"forest_pflanzen/pattern/tree_type_{int(entry['id'])}_phase_4.webp"
            if entry['webp'] != path:
                raise ValueError(f'Bitte den Vorschaubildpfad für {name} prüfen.')
            copy(path)
            images[name] = {'webp': path}
    (out / 'pflanzen.json').write_text(json.dumps(images), encoding='utf-8')
    print(f'{len(models)} Modelle und {len(images)} Vorschaubilder bereit.')


if __name__ == '__main__':
    build()
