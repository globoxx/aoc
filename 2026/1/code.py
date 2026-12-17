import re

from collections import Counter

def extract_tuples(text: str):
    text = text.strip().replace("\n", " ")

    # Extract all numbers from the text
    numbers = re.findall(r"\d+", text)
    return tuple(map(int, numbers))

with open('2026/1/input') as f:
    lines = [line.strip() for line in f.read().strip().splitlines()]
    print(lines)
    numbers = [int(line) for line in lines]
    print(numbers)

    count = Counter(numbers)
    print(count)
    m = 1
    for n, c in count.most_common()[::-1][:3]:
        m *= n
    print(m)
