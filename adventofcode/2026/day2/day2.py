import fileinput
from collections import Counter

COLORS = "roygbv"


def dist(a, b):
    s = COLORS
    return (s.index(b) - s.index(a)) % len(s) or len(s)


# (color, dist) pairs sorted by decreasing distance
DISTANCES = {
    current: dict(sorted(
        ((color, dist(current, color)) for color in COLORS),
        key=lambda item: item[1],
        reverse=True,
    ))
    for current in COLORS
}


def part1(inp):
    current = "r"
    total_dist = 0
    for c in inp:
        d = DISTANCES[current][c]
        current = c
        total_dist += d
    return total_dist


def part2(inp):
    counts = Counter(inp)
    current = "r"
    total = 0
    while any(counts.values()):
        dists = iter(DISTANCES[current].items())
        candidate, dist = next(dists)  # get color w/ greatest distance
        while counts[candidate] == 0:  # if this color runs empty, get the next greatest one
            candidate, dist = next(dists)
        current = candidate
        counts[candidate] -= 1
        total += dist
    return total


def main(inp):
    print("Part 1: ", part1(inp))
    print("Part 2: ", part2(inp))


def test_part1():
    test_cases = (("obbvb", 16), ("roygbv", 11), ("vbgyor", 30), ("vvvvvv", 35))
    for inp, expected in test_cases:
        actual = part1(inp)
        assert actual == expected, f"For input \"{inp}\": expected {expected} but got {actual}."


def test_part2():
    test_cases = (("rybryb", 32), ("vrvbvg", 33), ("groovyyoyo", 55), ("roygbvroygbvroygbv", 103))
    for inp, expected in test_cases:
        actual = part2(inp)
        assert actual == expected, (f'For input "{inp}": expected {expected} but got {actual}.')


if __name__ == '__main__':
    with fileinput.input() as f:
        inp = next((x.rstrip() for x in f), "")
    main(inp)
