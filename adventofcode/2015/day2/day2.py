import fileinput
from functools import reduce
from operator import mul


def part1(inp):
    total = 0
    for line in inp:
        l, w, h = map(int, line.split("x"))
        faces = [l * w, w * h, h * l]
        total += sum(2 * x for x in faces) + min(faces)
    print("Part 1: ", total)


def part2(inp):
    total = 0
    for line in inp:
        line = list(map(int, line.split("x")))
        total += sum(sorted(line)[:2]) * 2 + reduce(mul, line, 1)
    print("Part 2:", total)


def main(f):
    lines = [x.rstrip() for x in f]
    part1(lines)
    part2(lines)


if __name__ == "__main__":
    with fileinput.input() as f:
        main(f)
