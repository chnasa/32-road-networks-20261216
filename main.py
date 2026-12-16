"""Fastest multi-source shortest paths on up to 32 directed road networks.

Input (grader):  /input/<id>.in   -- first integer T, then per map
                 "N M S", S hub indices, then M roads "u v w".
Output (grader): /output/<id>.out -- one line per map:
                 "<reachable nodes> <sum of shortest distances>".
Local fallback:  when /input does not exist, read stdin and write stdout
                 (so the public sample can be piped through).

Method, chosen per map after one pass over its roads:
  * Roads are stored packed in one int each, (v << 20) | w, in adjacency
    lists; w <= 10**6 < 2**20 and v < 5000, so packing is lossless.
  * Small road lengths (max w <= 256) on a reasonably dense map use a
    bucket Dijkstra: nodes sharing a tentative distance share one bucket
    (a dict from distance to node list), and a small heap holds only the
    distinct pending distances.  Unlike a plain Dial scan this never walks
    empty distance gaps, so a long chain of equal roads stays fast.
  * Otherwise a binary-heap Dijkstra whose entries are also packed into
    one int, (distance << 13) | node, so heap comparisons are plain int
    comparisons with no tuple allocation.
  * All hubs start at distance 0 in a single run (multi-source), instead
    of one run per hub.

Parsing uses the C scanner behind the json module (_json.make_scanner)
directly: importing json itself costs several milliseconds of CPU per
run, importing _json costs almost nothing, and the scanner parses a
comma-separated integer list far faster than map(int, data.split()).
Whitespace is translated to commas in C before scanning.
"""

import os
import sys
from heapq import heapify, heappop, heappush


class _ScannerContext:
    """The attributes _json.make_scanner reads from a JSONDecoder."""

    object_hook = None
    parse_int = int
    parse_float = float
    parse_constant = float
    strict = True
    object_pairs_hook = None
    memo = {}


try:
    from _json import make_scanner

    _scan = make_scanner(_ScannerContext())
except Exception:  # non-CPython or a future _json without make_scanner
    _scan = None
_TO_COMMA = str.maketrans(" \n\t\r", ",,,,")


def parse_ints(data):
    """Parse every integer in *data* (bytes) into a list of ints."""
    if not data.strip():
        return []
    if _scan is None:
        return list(map(int, data.split()))
    text = data.decode().translate(_TO_COMMA)
    if ",," in text:
        # Repeated whitespace (blank lines, CRLF, double spaces) would
        # break the scanner list; fall back to the plain split parse.
        return list(map(int, data.split()))
    # Whitespace at either end became a comma there; a dummy 0 on that
    # side keeps the list valid and is sliced off again.
    try:
        if text[0] == ",":
            if text[-1] == ",":
                return _scan("[0" + text + "0]", 0)[0][1:-1]
            return _scan("[0" + text + "]", 0)[0][1:]
        if text[-1] == ",":
            return _scan("[" + text + "0]", 0)[0][:-1]
        return _scan("[" + text + "]", 0)[0]
    except Exception:
        return list(map(int, data.split()))


def solve(ints):
    """Return one "count sum" line per map in the flat integer list."""
    if not ints:
        return []
    lines = []
    index = 1
    for _ in range(ints[0]):
        n, m, s = ints[index], ints[index + 1], ints[index + 2]
        index += 3
        hubs = ints[index:index + s]
        index += s

        adjacency = [[] for _ in range(n)]
        max_w = 0
        roads = iter(ints[index:index + 3 * m])
        index += 3 * m
        for u, v, w in zip(roads, roads, roads):
            adjacency[u].append((v << 20) | w)
            if w > max_w:
                max_w = w

        infinity = 10 ** 18
        dist = [infinity] * n
        count = 0
        total = 0

        if max_w <= 256 and m > n:
            # Bucket Dijkstra: one bucket per distinct pending distance.
            buckets = {0: []}
            for hub in hubs:
                if dist[hub]:
                    dist[hub] = 0
                    buckets[0].append(hub)
            pending = [0]
            while pending:
                current = heappop(pending)
                bucket = buckets.pop(current, None)
                if bucket is None:
                    continue
                while bucket:
                    node = bucket.pop()
                    if dist[node] != current:
                        continue
                    count += 1
                    total += current
                    for road in adjacency[node]:
                        target = road >> 20
                        new_dist = current + (road & 1048575)
                        if new_dist < dist[target]:
                            dist[target] = new_dist
                            waiting = buckets.get(new_dist)
                            if waiting is None:
                                buckets[new_dist] = [target]
                                heappush(pending, new_dist)
                            else:
                                waiting.append(target)
        else:
            # Packed-entry binary-heap Dijkstra.
            heap = []
            for hub in hubs:
                if dist[hub]:
                    dist[hub] = 0
                    heap.append(hub)
            heapify(heap)
            while heap:
                entry = heappop(heap)
                node = entry & 8191
                current = entry >> 13
                if current != dist[node]:
                    continue
                count += 1
                total += current
                for road in adjacency[node]:
                    target = road >> 20
                    new_dist = current + (road & 1048575)
                    if new_dist < dist[target]:
                        dist[target] = new_dist
                        heappush(heap, (new_dist << 13) | target)

        lines.append("%d %d" % (count, total))
    return lines


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if os.path.isdir(input_dir):
        names = sorted(name for name in os.listdir(input_dir)
                       if name.endswith(".in"))
        for name in names:
            with open(os.path.join(input_dir, name), "rb") as handle:
                lines = solve(parse_ints(handle.read()))
            os.makedirs(output_dir, exist_ok=True)
            out_name = name[:-3] + ".out"
            with open(os.path.join(output_dir, out_name), "wb") as handle:
                handle.write(("\n".join(lines) + "\n").encode())
    else:
        lines = solve(parse_ints(sys.stdin.buffer.read()))
        sys.stdout.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
