import fileinput
from collections import defaultdict
from itertools import combinations


def main(lines):
    trees = defaultdict(set)
    for y, row in enumerate(lines):
        for x, char in enumerate(row):
            if char == "#":
                trees[y].add(x)

    total_squares = 0
    for y, row in trees.items():
        xs = sorted(row)
        for i, xa in enumerate(xs):
            for xb in xs[i + 1:]:  # pick a pair of trees in the same row
                dist = xb - xa
                # Check whether row y + dist has trees at both xa and xb; if so, they form a square.
                other_row = trees.get(y + dist, set())
                if xa in other_row and xb in other_row:
                    total_squares += 1
    print("Part 1: ", total_squares)

    trees = { complex(x, y) for y, row in enumerate(lines) for x, c in enumerate(row) if c == "#" }
    total_squares = 0
    for a, b in combinations(trees, 2):
        side = b - a
        for rotation in (1j, -1j):
            perpendicular = side * rotation
            if a + perpendicular in trees and b + perpendicular in trees:
                total_squares += 1
    print("Part 2: ", total_squares // 4)



if __name__ == '__main__':
    with fileinput.input() as f:
        lines = [x.rstrip() for x in f]
    main(lines)
