import json
import os
import random
import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import splprep, splev
from shapely.geometry import Polygon, Point, LineString

BROJ_TOCAKA = 500


def random_tocka_u_segmentu(segment_tocke):
    poligon = Polygon(segment_tocke)
    minx, miny, maxx, maxy = poligon.bounds # segmentu opisani pravokutnik 
    while True:
        x = random.uniform(minx, maxx)
        y = random.uniform(miny, maxy)
        if poligon.contains(Point(x, y)):   # ako je tocka u segmentu vrati je
            return [x, y]


def zagladi_putanju(tocke):
    # zatvaranje kruga
    zatvorene = np.array(tocke + [tocke[0]])
    
    tck, u = splprep([zatvorene[:, 0], zatvorene[:, 1]], s=0, per=True)
    puno_tocaka = np.linspace(0, 1, BROJ_TOCAKA)
    x_novo, y_novo = splev(puno_tocaka, tck)
    
    return list(zip(x_novo, y_novo))


def sredina_start_linije(segmenti):
    seg0 = Polygon(segmenti[0])
    seg_zadnji = Polygon(segmenti[-1])
    presjek = seg0.intersection(seg_zadnji)
    
    c = presjek.centroid
    return [c.x, c.y]


def generiraj_validnu_putanju(putanja_datoteke):
    with open(putanja_datoteke, "r") as f:
        podaci = json.load(f)

    vanjske = podaci["vanjske"]
    unutarnje = podaci["unutarnje"]
    segmenti = podaci["segmenti"]
    centri = podaci["centri"]

    poligon_staze = Polygon(vanjske, [unutarnje])
    start_centar = sredina_start_linije(segmenti)

    # 1. Odabir po jedne random točke u svakom segmentu
    odabrane_tocke = [random_tocka_u_segmentu(seg) for seg in segmenti]

    # 2. Gladenje putanje
    kontrolne_tocke = [start_centar] + odabrane_tocke
    glatka_linija = zagladi_putanju(kontrolne_tocke)

    # 3. provjera i korekcija ako linija izlazi izvan staze
    max_pokusaja = len(segmenti) * 2
    for _ in range(max_pokusaja):
        linija_geom = LineString(glatka_linija)
        
        # Ako je cijela glatka putanja strogo unutar staze, gotovi smo!
        if poligon_staze.contains(linija_geom):
            break

        # Pronađi dio linije koji strši izvan staze
        dio_izvan = linija_geom.difference(poligon_staze)
        tocka_greske = dio_izvan.representative_point()

        # Nađi segment kojem je ta točka izlijetanja najbliža
        najblizi_idx = min(
            range(len(segmenti)),
            key=lambda i: Polygon(segmenti[i]).distance(tocka_greske)
        )

        # Pomakni drugu točku (najblizi_idx) na centar; ako je već na centru, pomakni prvu (najblizi_idx - 1)
        if odabrane_tocke[najblizi_idx] != centri[najblizi_idx]:
            odabrane_tocke[najblizi_idx] = centri[najblizi_idx]
        elif najblizi_idx > 0 and odabrane_tocke[najblizi_idx - 1] != centri[najblizi_idx - 1]:
            odabrane_tocke[najblizi_idx - 1] = centri[najblizi_idx - 1]

        kontrolne_tocke = [start_centar] + odabrane_tocke
        glatka_linija = zagladi_putanju(kontrolne_tocke)

    # 4. Spremanje konačne putanje u datoteku
    konacna_putanja = [[float(x), float(y)] for x, y in glatka_linija]
    podaci["putanja"] = konacna_putanja

    with open(putanja_datoteke, "w") as f:
        json.dump(podaci, f, indent=4)

    # 5. Vizualna provjera u Matplotlibu
    fig, ax = plt.subplots(figsize=(8, 8))
    vx, vy = zip(*vanjske)
    ux, uy = zip(*unutarnje)
    px, py = zip(*konacna_putanja)
    kx, ky = zip(*kontrolne_tocke)

    ax.plot(vx, vy, "k-", linewidth=1.5, label="Vanjski rub")
    ax.plot(ux, uy, "k-", linewidth=1.5, label="Unutarnji rub")
    ax.plot(px, py, "r-", linewidth=2, label="Zaglađena putanja")
    ax.scatter(kx, ky, color="blue", zorder=5, label="Kontrolne točke")
    ax.scatter([start_centar[0]], [start_centar[1]], color="green", s=100, zorder=6, label="Start/Cilj centar")

    ax.set_aspect("equal")
    ax.legend()
    plt.title("Generirana i zaglađena putanja po segmentima")
    plt.show()


putanja = os.path.join("staze", "nacrtana_staza.txt")
generiraj_validnu_putanju(putanja)