#!/usr/bin/env python3
"""Génère un monde Gazebo à partir d'une carte d'occupation (map_server : .yaml + .pgm).

Chaque cellule occupée devient un mur (boîte statique) de hauteur fixe. Les cellules sont
regroupées en rectangles (segments horizontaux, puis fusion des segments identiques de
lignes consécutives) pour limiter le nombre de boîtes. Les cellules libres et inconnues
restent vides. Le repère du monde est celui de la carte : une pose (x, y) dans Gazebo est
la même pose dans le repère map.

Usage (python3 seul, sans ROS) :
  python3 carte_vers_monde.py maps/labo_2026-12-04.yaml \
      ros2_ws/src/robot_nav/worlds/labo.world [--hauteur 0.5]
"""
import argparse
import os

import yaml


def lire_pgm(chemin):
    """Lit un PGM binaire (P5, 8 bits). Renvoie (largeur, hauteur, pixels ligne par ligne)."""
    with open(chemin, 'rb') as f:
        data = f.read()
    champs, i = [], 0
    while len(champs) < 4:                     # P5, largeur, hauteur, valeur max
        while data[i:i + 1].isspace():
            i += 1
        if data[i:i + 1] == b'#':              # commentaire jusqu'à la fin de ligne
            i = data.index(b'\n', i) + 1
            continue
        j = i
        while not data[j:j + 1].isspace():
            j += 1
        champs.append(data[i:j])
        i = j
    if champs[0] != b'P5' or int(champs[3]) > 255:
        raise ValueError(f'{chemin} : seul le PGM binaire 8 bits (P5) est géré')
    larg, haut = int(champs[1]), int(champs[2])
    pix = data[i + 1:i + 1 + larg * haut]      # un seul blanc après la valeur max
    return larg, haut, [pix[r * larg:(r + 1) * larg] for r in range(haut)]


def occupation(carte_yaml):
    """Renvoie (meta, grille booléenne des cellules occupées, ligne 0 = haut de l'image)."""
    with open(carte_yaml) as f:
        meta = yaml.safe_load(f)
    image = os.path.join(os.path.dirname(os.path.abspath(carte_yaml)), meta['image'])
    larg, haut, lignes = lire_pgm(image)
    seuil, negate = meta['occupied_thresh'], meta.get('negate', 0)

    def occupe(v):   # même règle que map_server
        p = v / 255.0 if negate else (255 - v) / 255.0
        return p > seuil
    return meta, larg, haut, [[occupe(v) for v in ligne] for ligne in lignes]


def rectangles(grille):
    """Rectangles (ligne0, col0, ligne1, col1), bornes incluses, couvrant exactement
    les cellules occupées."""
    ouverts, finis = {}, []                    # (col0, col1) -> ligne0
    for r, ligne in enumerate(grille + [[False] * len(grille[0])]):
        segments, c = set(), 0
        while c < len(ligne):
            if ligne[c]:
                c0 = c
                while c < len(ligne) and ligne[c]:
                    c += 1
                segments.add((c0, c - 1))
            c += 1
        for seg in list(ouverts):
            if seg not in segments:            # le rectangle s'arrête à la ligne précédente
                finis.append((ouverts.pop(seg), seg[0], r - 1, seg[1]))
        for seg in segments:
            ouverts.setdefault(seg, r)
    return finis


def monde_sdf(nom, meta, haut, rects, hauteur):
    res = meta['resolution']
    ox, oy = meta['origin'][0], meta['origin'][1]
    boites = []
    for k, (r0, c0, r1, c1) in enumerate(rects):
        x = ox + (c0 + c1 + 1) / 2 * res
        y = oy + (haut - (r0 + r1 + 1) / 2) * res
        sx, sy = (c1 - c0 + 1) * res, (r1 - r0 + 1) * res
        geo = (f'<pose>{x:.3f} {y:.3f} {hauteur / 2:.3f} 0 0 0</pose>'
               f'<geometry><box><size>{sx:.3f} {sy:.3f} {hauteur:.3f}</size></box></geometry>')
        gris = '<ambient>0.6 0.6 0.6 1</ambient><diffuse>0.6 0.6 0.6 1</diffuse>'
        boites.append(f'        <collision name="c{k}">{geo}</collision>\n'
                      f'        <visual name="v{k}">{geo}<material>{gris}</material></visual>')
    return f'''<?xml version="1.0"?>
<!-- Monde généré par robot_nav/carte_vers_monde.py à partir de {nom} : ne pas éditer à la main.
     {len(rects)} boîtes de {hauteur} m de haut. Repère du monde = repère map de la carte. -->
<sdf version="1.6">
  <world name="labo">
    <include><uri>model://ground_plane</uri></include>
    <include><uri>model://sun</uri></include>
    <scene><shadows>false</shadows></scene>
    <physics type="ode">
      <real_time_update_rate>1000.0</real_time_update_rate>
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1</real_time_factor>
    </physics>
    <model name="murs">
      <static>true</static>
      <link name="murs">
{chr(10).join(boites)}
      </link>
    </model>
  </world>
</sdf>
'''


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('carte', help='fichier .yaml de la carte (map_server)')
    ap.add_argument('sortie', help='fichier .world à écrire')
    ap.add_argument('--hauteur', type=float, default=0.5, help='hauteur des murs (m)')
    a = ap.parse_args()
    meta, larg, haut, grille = occupation(a.carte)
    rects = rectangles(grille)
    with open(a.sortie, 'w') as f:
        f.write(monde_sdf(os.path.basename(a.carte), meta, haut, rects, a.hauteur))
    n = sum(map(sum, grille))
    print(f'{a.sortie} : {n} cellules occupées -> {len(rects)} boîtes '
          f'({larg * meta["resolution"]:.1f} x {haut * meta["resolution"]:.1f} m)')


if __name__ == '__main__':
    main()
