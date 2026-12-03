import fileinput
from collections import Counter
from functools import reduce
from operator import mul


def least_common(counter, n):
    return counter.most_common()[:-n-1:-1]


def main(inp):
    count = Counter(int(x) for x in inp)
    print("Part 1: ", reduce(mul, (x[0] for x in count.most_common(3)), 1))
    print("Part 2: ", reduce(mul, (x[0] for x in least_common(count, 3)), 1))


if __name__ == '__main__':
    with fileinput.input() as f:
        lines = [x.rstrip() for x in f]
    main(lines)
