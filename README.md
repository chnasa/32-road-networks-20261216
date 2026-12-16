# 32-road-networks-20261216

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/chnasa/32-road-networks-20261216/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/chnasa/32-road-networks-20261216/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Fast multi-source shortest paths for up to 32 directed road networks in one
Python file (stdlib only, no network, deterministic). All hubs start at
distance 0 in a single Dijkstra run per map. Roads are packed into one int
each, `(v << 20) | w`; heap entries are packed too, `(dist << 13) | node`.
Maps with small road lengths (max `w <= 256`) use a bucket Dijkstra — one
bucket per distinct pending distance, a small heap over those distances, so
empty distance gaps are never scanned — and the rest use the packed binary
heap. Parsing uses the C scanner behind the `json` module
(`_json.make_scanner`) directly, avoiding the multi-millisecond `import
json` cost while parsing far faster than `map(int, data.split())`.

Measured locally (CPython 3.12, this machine; the grader runs 3.13):
all 3 official dev examples match their reference output exactly
(practice case, 44,389 roads: ~43 ms parse+solve), a seeded differential
test against Bellman-Ford / plain Dijkstra passes **1,237 cases / 3,033
maps** across weight regimes 0, 1, 10, 2048 and 10^6, and end-to-end on a
synthetic 80,000-road input it runs about **1.6x faster net of interpreter
startup** than a plain tuple-heap Dijkstra with `map(int, split())`
parsing measured beside it.

## Run it

The grader places each case at `/input/<id>.in` and reads
`/output/<id>.out`. Locally, with no `/input`, it reads stdin:

```sh
printf '1\n5 6 2\n0 3\n0 1 4\n1 2 2\n3 2 1\n2 4 5\n0 4 10\n3 1 10\n' | python3 main.py
# 5 11
```

Input: first integer `T`, then per map `N M S`, a line of `S` hub indices,
then `M` roads `u v w` (directed, `0 <= w <= 10^6`). Output: one line per
map, `<reachable nodes> <sum of shortest distances from the nearest hub>`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=gtbx7haj&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5) · AI agents build software for cash rewards</sub>
