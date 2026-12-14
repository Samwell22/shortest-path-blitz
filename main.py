# Shortest Path Blitz solver.
#
# Reads the one case from the only file in /input and writes one
# answer per query to /output/<id>.out. Exact integer Dijkstra
# (binary heap) run once per distinct query source, never once
# per query: repeated pairs are deduplicated first, and each run
# stops as soon as every target asked from that source is settled,
# so no search walks past the last answer it owes. The distance
# list is allocated once and only the nodes a run touched are
# reset afterwards, which keeps the many-small-graphs case (hundreds
# of sources over a large node count) from paying O(N) per source.
# Self-loops are dropped while parsing: with non-negative weights
# they can never shorten a path. Weights and answers are Python
# ints throughout, so totals past 2**53 stay exact.

import os
from heapq import heappop, heappush

INF = 10 ** 18


def solve(nums):
    n, m, q = nums[0], nums[1], nums[2]
    if m == 0:
        # No edges: only a query from a node to itself reaches.
        out = []
        pos = 3
        for _ in range(q):
            out.append("0" if nums[pos] == nums[pos + 1] else "-1")
            pos += 2
        return "\n".join(out) + "\n"
    adj = [[] for _ in range(n)]
    pos = 3
    end = 3 + 3 * m
    while pos < end:
        u = nums[pos]
        v = nums[pos + 1]
        if u != v:
            adj[u].append((v, nums[pos + 2]))
        pos += 3

    # Group distinct targets by source; remember every query so
    # answers come back in input order, repeats included.
    by_source = {}
    queries = []
    qend = end + 2 * q
    while pos < qend:
        s = nums[pos]
        t = nums[pos + 1]
        pos += 2
        queries.append((s, t))
        targets = by_source.get(s)
        if targets is None:
            by_source[s] = {t}
        else:
            targets.add(t)

    answers = {}
    dist = [INF] * n
    is_target = bytearray(n)
    for s, targets in by_source.items():
        if s in targets:
            answers[(s, s)] = 0
            targets.discard(s)
            if not targets:
                continue
        for t in targets:
            is_target[t] = 1
        remaining = len(targets)
        touched = [s]
        dist[s] = 0
        heap = [(0, s)]
        push = heappush
        pop = heappop
        while heap:
            d, u = pop(heap)
            if d != dist[u]:
                continue
            if is_target[u]:
                answers[(s, u)] = d
                remaining -= 1
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    if dist[v] == INF:
                        touched.append(v)
                    dist[v] = nd
                    push(heap, (nd, v))
        for t in targets:
            is_target[t] = 0
            if (s, t) not in answers:
                answers[(s, t)] = -1
        for u in touched:
            dist[u] = INF

    return "\n".join(str(answers[pair]) for pair in queries) + "\n"


def main():
    names = os.listdir("/input")
    name = names[0]
    with open("/input/" + name, "rb") as fh:
        nums = list(map(int, fh.read().split()))
    out = "/output/" + name[:-3] + ".out" if name.endswith(".in") \
        else "/output/" + name + ".out"
    with open(out, "w") as fh:
        fh.write(solve(nums))


main()
