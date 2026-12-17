import re
import itertools

from pathlib import Path
import sys

parent_dir = Path(__file__).resolve().parent.parent

if str(parent_dir) not in sys.path:
    sys.path.insert(0, str(parent_dir))

from utils import Board, Point
from collections import Counter, deque

from functools import cache
import math

import networkx as nx
    
with open('2026/6/input.txt') as f:
    lines = f.read().strip().split()
    print(lines)

    G = nx.Graph()
    for line in lines:
        source = int(line.split('-')[0])
        destinations = [int(x) for x in line.split('-')[1].split(',')]

        for dest in destinations:
            G.add_edge(source, dest)

    center = nx.center(G)
    nx.grid_2d_graph
    print(center)

    ancres = {
        1: (47, 30),
        2: (29, 59),
        3: (56, 35),
    }

    dist1 = nx.single_source_shortest_path_length(G, 1)
    dist2 = nx.single_source_shortest_path_length(G, 2)
    dist3 = nx.single_source_shortest_path_length(G, 3)

    (x1, y1), (x2, y2), (x3, y3) = ancres[1], ancres[2], ancres[3]
    pas = (abs(x1 - x2) + abs(y1 - y2)) // dist1[2]
    N = math.isqrt(G.number_of_nodes())

    # 1. Trouver les coordonnées des 4 coins (degré == 2)
    coins = [n for n, d in G.degree() if d == 2]
    pos_coins = {}
    for c in coins:
        cible_c = (dist1[c], dist2[c], dist3[c])
        pts_c = []
        for dx in range(-N + 1, N):
            for dy in range(-N + 1, N):
                x = x1 + dx * pas
                y = y1 + dy * pas
                d1 = (abs(x - x1) + abs(y - y1)) // pas
                d2 = (abs(x - x2) + abs(y - y2)) // pas
                d3 = (abs(x - x3) + abs(y - y3)) // pas
                if (d1, d2, d3) == cible_c:
                    pts_c.append((x, y))
        pos_coins[c] = pts_c

    # 2. Identifier la combinaison exacte des 4 coins et calculer la distance de chacun vers 2026
    cote = (N - 1) * pas
    dist_coins = {c: nx.single_source_shortest_path_length(G, c) for c in coins}

    for comb in itertools.product(*(pos_coins[c] for c in coins)):
        xs = [p[0] for p in comb]
        ys = [p[1] for p in comb]
        x_min, x_max = min(xs), max(xs)
        y_min, y_max = min(ys), max(ys)

        if len(set(comb)) == 4 and (x_max - x_min) == cote and (y_max - y_min) == cote:
            if all(x_min <= ax <= x_max and y_min <= ay <= y_max for ax, ay in ancres.values()):
                # Associer chaque coin c à sa coordonnée exacte (cx, cy)
                coin_vers_xy = dict(zip(coins, comb))

                # Chercher l'UNIQUE point (x, y) qui respecte à la fois 1, 2, 3 ET les 4 coins !
                for x in range(x_min, x_max + 1, pas):
                    for y in range(y_min, y_max + 1, pas):
                        ok_ancres = all(
                            (abs(x - ax) + abs(y - ay)) // pas == d[2026]
                            for (ax, ay), d in [(ancres[1], dist1), (ancres[2], dist2), (ancres[3], dist3)]
                        )
                        ok_coins = all(
                            (abs(x - cx) + abs(y - cy)) // pas == dist_coins[c][2026]
                            for c, (cx, cy) in coin_vers_xy.items()
                        )
                        if ok_ancres and ok_coins:
                            print(f"SOLUTION UNIQUE : {x},{y}")
            


            


    

        

