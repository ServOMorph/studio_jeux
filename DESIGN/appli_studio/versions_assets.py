import json, re
from datetime import datetime
from pathlib import Path

ICI = Path(__file__).resolve().parent
PROD = Path('D:/ServOMorph/Anim3D/productions')
RUNS = [Path('D:/ServOMorph/Anim3D/_codex/runs'), ICI.parents[1] / '_codex' / 'runs']


def modeles():
    trouves = {}
    for racine in RUNS:
        for log in sorted(racine.glob('*/log.txt'), key=lambda p: p.stat().st_mtime):
            entete = log.read_bytes()[:3000].decode('utf-8', 'ignore').replace('\x00', '')
            m = re.search(r'^model: (\S+)', entete, re.M)
            rapport = log.with_name('rapport.md')
            if not m or not rapport.exists():
                continue
            texte = rapport.read_text(encoding='utf-8', errors='ignore')
            premier = re.search(r'productions[/\\](\d{8}-\d{6}-\w+)', texte)
            if not premier:
                continue
            noms = set(re.findall(r'productions[/\\](\d{8}-\d{6}-Retouche\w+)', texte)) or {premier.group(1)}
            for nom in noms:
                trouves[nom] = m.group(1)
    return trouves


def main():
    connus, assets = modeles(), {}
    for d in sorted(PROD.iterdir()):
        m = re.match(r'(\d{8}-\d{6})-(\w+)$', d.name)
        if not m or not d.is_dir():
            continue
        cle = re.sub(r'^(Retouche|Bonus)', '', m.group(2))
        cle = {'CoreDiveEtabli': 'Etabli'}.get(cle, cle)
        glb = next(d.glob('*.glb'), None)
        apercu = next((d / n for n in ('apercu_contexte.png', 'apercu.png', 'reference.png') if (d / n).exists()), None)
        assets.setdefault(cle, []).append({
            'date': datetime.strptime(m.group(1), '%Y%m%d-%H%M%S').isoformat(),
            'modele': connus.get(d.name, 'inconnu'),
            'dossier': d.as_posix(),
            'glb': glb.as_posix() if glb else None,
            'apercu': apercu.as_posix() if apercu else None,
        })
    (ICI / 'assets_versions.json').write_text(json.dumps(assets, ensure_ascii=False, indent=1), encoding='utf-8')
    for cle, versions in assets.items():
        print(cle, [v['modele'] for v in versions])


main()
