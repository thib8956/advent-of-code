import fileinput


def main(inp):
    grid = [list(map(int, line)) for line in inp]
    h = len(grid)
    w = len(grid[0])
    print("Part 1: ", part1(grid, w, h))
    print("Part 2: ", part2(grid, w, h))


def part1(grid, w, h):
    visible = set()

    for y in range(h):
        # left -> right
        max_h = -1
        for x in range(w):
            if grid[y][x] > max_h:
                visible.add((x, y))
                max_h = grid[y][x]

        # right -> left
        max_h = -1
        for x in range(w - 1, -1, -1):
            if grid[y][x] > max_h:
                visible.add((x, y))
                max_h = grid[y][x]

    for x in range(w):
        # top -> bottom
        max_h = -1
        for y in range(h):
            if grid[y][x] > max_h:
                visible.add((x, y))
                max_h = grid[y][x]

        # bottom -> top
        max_h = -1
        for y in range(h - 1, -1, -1):
            if grid[y][x] > max_h:
                visible.add((x, y))
                max_h = grid[y][x]

    return len(visible)

def part2(grid, w, h):
    best_score = 0
    for x in range(w):
        for y in range(h):
            score = 1
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                nx, ny = x + dx, y + dy
                dist = 0
                while 0 <= nx < w and 0 <= ny < h:
                    dist += 1
                    if grid[ny][nx] >= grid[y][x]:
                        break
                    nx += dx
                    ny += dy
                score *= dist
            best_score = max(best_score, score)
    return best_score


if __name__ == "__main__":
    with fileinput.input() as f:
        lines = [x.rstrip() for x in f]
    main(lines)
