import re

from collections import Counter

with open('2026/2/input') as f:
    line = list([line.strip() for line in f.read().strip().splitlines()][0])
    print(line)

    waypoints = list("roygbv")
    print(waypoints)

    total_dist = 0
    position = "r"
    for i, origin_w in enumerate(line):
        available_w = set(line[i:])
        max_dist = 0
        max_w = origin_w
        for w in available_w:
            dist = waypoints.index(w) - waypoints.index(position)
            if dist <= 0:
                dist += 6
            if dist > max_dist:
                max_dist = dist
                max_w = w
        max_w_i = line[i:].index(max_w) + i
        line[max_w_i] = origin_w
        line[i] = max_w
        total_dist += max_dist
        print(position, max_w, max_dist)
        position = max_w

    print(line)
    print(total_dist)