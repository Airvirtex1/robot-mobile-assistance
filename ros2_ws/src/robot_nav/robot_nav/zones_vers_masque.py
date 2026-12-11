#!/usr/bin/env python3
"""Génère le masque des zones interdites (Nav2 KeepoutFilter) d'une carte.

Les zones sont des polygones (x, y) dans le repère de la carte : <carte>_zones.yaml, à côté
de <carte>.yaml. Le masque a la même taille, la même résolution et la même origine que la carte.

Chaque zone est agrandie de sa marge seulement : le planificateur (SmacPlannerHybrid) et le
contrôleur (ObstacleFootprint) vérifient le contour entier du robot. Ajouter en plus le rayon du
robot compterait la zone deux fois et le bloquait à son bord (simulation du 10/12).

Appelé par nav_sim.launch.py. À la main (python3 seul, sans ROS) :
  python3 zones_vers_masque.py maps/labo_2026-12-04.yaml /tmp/masque.yaml
"""
import argparse
import math
import os

import yaml

try:
    from robot_nav.carte_vers_monde import lire_pgm
except ImportError:              # lancé directement, sans ROS
    from carte_vers_monde import lire_pgm


def fichier_zones(carte_yaml):
    return os.path.splitext(carte_yaml)[0] + '_zones.yaml'


def distance(x, y, poly):
    """Distance (m) du point au polygone, 0 à l'intérieur."""
    dedans, d = False, math.inf
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            dedans = not dedans
        long2 = (x2 - x1) ** 2 + (y2 - y1) ** 2
        t = max(0.0, min(1.0, ((x - x1) * (x2 - x1) + (y - y1) * (y2 - y1)) / long2)) if long2 else 0.0
        d = min(d, math.hypot(x - x1 - t * (x2 - x1), y - y1 - t * (y2 - y1)))
    return 0.0 if dedans else d


def generer(carte_yaml, sortie_yaml):
    """Écrit le masque (.yaml + .pgm). Renvoie le nombre de cellules interdites."""
    with open(carte_yaml) as f:
        meta = yaml.safe_load(f)
    with open(fichier_zones(carte_yaml)) as f:
        cfg = yaml.safe_load(f)
    image = os.path.join(os.path.dirname(os.path.abspath(carte_yaml)), meta['image'])
    larg, haut, _ = lire_pgm(image)
    res, (ox, oy) = meta['resolution'], meta['origin'][:2]
    zones = [([tuple(p) for p in z['points']], z.get('marge', cfg.get('marge', 0.0)))
             for z in cfg['zones']]
    for z, (poly, _) in zip(cfg['zones'], zones):
        if len(poly) < 3:
            raise ValueError(f"zone '{z.get('nom')}' : au moins 3 points attendus")
    pix = bytearray()
    for r in range(haut):
        y = oy + (haut - r - 0.5) * res
        for c in range(larg):
            x = ox + (c + 0.5) * res
            pix.append(0 if any(distance(x, y, p) <= m for p, m in zones) else 254)
    pgm = os.path.splitext(sortie_yaml)[0] + '.pgm'
    with open(pgm, 'wb') as f:
        f.write(b'P5\n%d %d\n255\n' % (larg, haut) + bytes(pix))
    with open(sortie_yaml, 'w') as f:
        yaml.safe_dump({'image': os.path.basename(pgm), 'mode': 'trinary', 'resolution': res,
                        'origin': meta['origin'], 'negate': 0,
                        'occupied_thresh': 0.65, 'free_thresh': 0.25}, f)
    return pix.count(0)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('carte', help='fichier .yaml de la carte (avec <carte>_zones.yaml à côté)')
    ap.add_argument('sortie', help='masque .yaml à écrire (le .pgm est écrit à côté)')
    a = ap.parse_args()
    print(f'{a.sortie} : {generer(a.carte, a.sortie)} cellules interdites')


if __name__ == '__main__':
    main()
