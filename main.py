"""Fastest maze shortest-path solver.

Core idea: any S->E walk with `a` moves that step away from E (Manhattan
distance +1) and `t` moves that step toward E satisfies t - a = Manhattan
distance, so its length is Manhattan + 2a.  Minimising the length is the
same as minimising the number of away moves, which is a 0-1 BFS: toward
moves cost 0, away moves cost 1.

The zero-cost closure (every cell reachable by toward moves only) is
computed one row at a time with Python integers as row bitmasks.  Scanning
rows in the direction of E, a row inherits reachability from the row
before it and then fills horizontally toward E inside each open segment.
The horizontal fill uses doubling shifts guarded by the open mask, so it
never jumps over a wall.  One closure pass therefore replaces hundreds of
ordinary BFS layers on open, random-wall, room and lattice mazes.

Small mazes use a whole-grid bitboard BFS instead (one big integer, the
newline byte acting as the wall column that stops row wrap), because the
per-row machinery is not worth it there.
"""

import os

# Byte translation tables: wall/newline -> '0' or 1, everything else open.
_TO_BIT = bytes(48 if i in (35, 10) else 49 for i in range(256))
_TO_WALL = bytes(1 if i in (35, 10) else 0 for i in range(256))


def _cell_bfs(data, width, start, goal):
    """Flat byte-grid BFS, the fallback for corridor mazes.

    Perfect and serpentine mazes need tens of thousands of away moves, so
    the detour layers stop paying; visiting every open cell once with a
    plain queue is faster there.  The grid is padded with a wall row top
    and bottom and the newline byte is a wall, so neighbour offsets never
    wrap and never leave the buffer.
    """
    seen = bytearray(b"\x01" * width + data.translate(_TO_WALL) + b"\x01" * width)
    start += width
    goal += width
    seen[start] = 1
    queue = [start]
    append = queue.append
    head = 0
    dist = 0
    while head < len(queue):
        dist += 1
        end = len(queue)
        for x in queue[head:end]:
            y = x - 1
            if not seen[y]:
                seen[y] = 1
                append(y)
            y = x + 1
            if not seen[y]:
                seen[y] = 1
                append(y)
            y = x - width
            if not seen[y]:
                seen[y] = 1
                append(y)
            y = x + width
            if not seen[y]:
                seen[y] = 1
                append(y)
        head = end
        if seen[goal]:
            return dist
    return -1


def _bitboard(data, width, start, goal):
    """Plain BFS where the frontier is one big integer bitmask."""
    n = len(data)
    unvisited = int(data.translate(_TO_BIT), 2)
    frontier = 1 << (n - 1 - start)
    target = 1 << (n - 1 - goal)
    unvisited ^= frontier
    dist = 0
    while frontier:
        dist += 1
        frontier = (
            (frontier << 1)
            | (frontier >> 1)
            | (frontier << width)
            | (frontier >> width)
        ) & unvisited
        if frontier & target:
            return dist
        unvisited ^= frontier
    return -1


def _detour(rows, cols, sr, sc, er, ec):
    """0-1 BFS over away moves; returns the exact shortest length."""
    manhattan = abs(er - sr) + abs(ec - sc)
    open_mask = [int(row.translate(_TO_BIT), 2) for row in rows]
    nrows = len(rows)
    visited = [0] * nrows
    seeds = [0] * nrows
    seeds[sr] = 1 << (cols - 1 - sc)
    row_step = 1 if er >= sr else -1
    # Bit position decreases as the column grows, so stepping toward a
    # larger column is a right shift of the row mask.
    toward_is_right_shift = ec >= sc
    goal_bit = 1 << (cols - 1 - ec)
    order = range(nrows) if row_step > 0 else range(nrows - 1, -1, -1)
    away = 0
    while True:
        prev_reach = 0
        reached_any = 0
        for r in order:
            seed = seeds[r] | prev_reach
            seeds[r] = 0
            if not seed:
                prev_reach = 0
                continue
            mask = open_mask[r] & ~visited[r]
            reach = seed & mask
            if reach:
                shift = 1
                guard = mask
                if toward_is_right_shift:
                    while shift < cols:
                        grown = reach | ((reach >> shift) & guard)
                        if grown == reach or grown == mask:
                            reach = grown
                            break
                        reach = grown
                        guard &= guard >> shift
                        shift <<= 1
                else:
                    while shift < cols:
                        grown = reach | ((reach << shift) & guard)
                        if grown == reach or grown == mask:
                            reach = grown
                            break
                        reach = grown
                        guard &= guard << shift
                        shift <<= 1
                visited[r] |= reach
                reached_any |= reach
                if r == er and reach & goal_bit:
                    return manhattan + 2 * away
                # Seeds for the next away layer: the cell one row back
                # and the cell one column back from every reached cell.
                back_row = r - row_step
                if 0 <= back_row < nrows:
                    seeds[back_row] |= reach
                seeds[r] |= (reach << 1) if toward_is_right_shift else (reach >> 1)
            prev_reach = reach
        if not reached_any:
            return -1
        away += 1
        # Corridor mazes (perfect, serpentine) need an away count in the
        # tens of thousands while covering almost nothing per layer.  If
        # 24 layers have covered under 4% of the open cells, or the
        # count runs past 150, hand over to the flat cell BFS instead of
        # paying for hundreds of nearly empty row passes.
        if away == 24:
            covered = sum(v.bit_count() for v in visited)
            total_open = sum(m.bit_count() for m in open_mask)
            if covered * 25 < total_open:
                return None
        elif away > 150:
            return None


def solve(data):
    """Shortest S->E length for one maze given as bytes, or -1."""
    nl = data.find(10)
    cols = nl if nl >= 0 else len(data)
    width = cols + 1
    start = data.find(83)
    goal = data.find(69)
    if len(data) <= 2500:
        return _bitboard(data, width, start, goal)
    sr, sc = divmod(start, width)
    er, ec = divmod(goal, width)
    answer = _detour(data.split(b"\n"), cols, sr, sc, er, ec)
    if answer is None:
        answer = _cell_bfs(data, width, start, goal)
    return answer


def main():
    in_dir = os.environ.get("MAZE_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAZE_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        blob = fh.read()
    answers = []
    for chunk in blob.rstrip(b"\n").split(b"\n\n"):
        if chunk:
            answers.append(str(solve(chunk)))
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
