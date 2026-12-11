import json
import os
import random
import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import splprep, splev
from shapely.geometry import Polygon, Point, LineString

BROJ_TOCAKA = 500


def odabir_tocke_segmenta(seg):
    poligon = Polygon(seg)
    minx, miny, maxx, maxy = poligon.bounds # segmentu opisani pravokutnik 
    while True:
        x = random.uniform(minx, maxx)
        y = random.uniform(miny, maxy)
        if poligon.contains(Point(x, y)):   # ako je tocka u segmentu vrati je
            return [x, y]


def zagladi_putanju(tocke):
    # zatvaranje kruga
    zatvoreno = np.array(tocke + [tocke[0]])
    
    tck, u = splprep([zatvoreno[:, 0], zatvoreno[:, 1]], s=0, per=True)
    puno_tocaka = np.linspace(0, 1, BROJ_TOCAKA)
    x_novo, y_novo = splev(puno_tocaka, tck)
    
    return list(zip(x_novo, y_novo))


def centar_start_linije(segmenti):
    seg0 = Polygon(segmenti[0])
    segn = Polygon(segmenti[-1])
    start_linija = seg0.intersection(segn)
    
    centar = start_linija.centroid
    return [centar.x, centar.y]


def izaberi_putanju(staza):
    with open(staza, "r") as f:
        podaci = json.load(f)

    

    vanjske = podaci["vanjske"]
    unutarnje = podaci["unutarnje"]
    centri = podaci["centri"]
    segmenti = [Polygon(seg) for seg in podaci["segmenti"]]

    staza_poligon = Polygon(vanjske, [unutarnje])
    start_centar = centar_start_linije(segmenti)

    # odabir po jedne random tocke u svakom segmentu (start_centar je na indeksu 0)
    odabrane_tocke = [start_centar] + [odabir_tocke_segmenta(seg) for seg in segmenti]

    # gladenje putanje
    glatka_putanja = zagladi_putanju(odabrane_tocke)

    # provjera i popravak ako linija izlazi izvan staze
    max_pokusaja = len(segmenti) * 2
    for _ in range(max_pokusaja):
        putanja = LineString(glatka_putanja)
        
        # ako je cijela putanja strogo unutar staze, gotovi smo
        if staza_poligon.contains(putanja):
            break

        # pronadi dio putanje koji izlazi izvan staze
        dio_izvan = putanja.difference(staza_poligon)
        tocka_greske = dio_izvan.representative_point()

        # nadi segment kojem je ta tocka najbliza
        najblizi_segment_idx = min(
            range(len(segmenti)),
            key=lambda i: segmenti[i].distance(tocka_greske)
        )

        # +1 jer je na indeksu 0 start_centar
        tocka_idx = najblizi_segment_idx + 1
        if odabrane_tocke[tocka_idx] != centri[najblizi_segment_idx]:
            odabrane_tocke[tocka_idx] = centri[najblizi_segment_idx]
            print("Popravljam segment:", najblizi_segment_idx)
        elif najblizi_segment_idx > 0 and odabrane_tocke[tocka_idx - 1] != centri[najblizi_segment_idx - 1]:
            odabrane_tocke[tocka_idx - 1] = centri[najblizi_segment_idx - 1]

        glatka_putanja = zagladi_putanju(odabrane_tocke)

    # spremanje konacne putanje u datoteku
    konacna_putanja = [[float(x), float(y)] for x, y in glatka_putanja]
    podaci["putanja"] = konacna_putanja
    podaci["odabrane_tocke"] = [[float(x), float(y)] for x, y in odabrane_tocke]

    with open(staza, "w") as f:
        json.dump(podaci, f, indent=4)

    print("Putanja napravljena")

putanja = os.path.join("staze", "nacrtana_staza.txt")
izaberi_putanju(putanja)