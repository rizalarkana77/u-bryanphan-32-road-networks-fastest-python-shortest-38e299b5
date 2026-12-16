#!/usr/bin/env python3
"""32 Road Networks: Fastest Python Shortest Paths.

For each of T directed weighted networks, multi-source Dijkstra from the
S hubs; print "<reachable count> <sum of shortest distances>".

Speed notes (pure stdlib, no numpy import to pay for):
- Large inputs are parsed with the C JSON scanner (whitespace translated
  to commas), roughly 2x faster than split/map(int); any format the JSON
  scanner rejects falls back to split/map(int).
- Edges are packed into single ints (v << bits | w) in adjacency lists,
  built from strided slices zipped together; self-loops are dropped.
- The frontier is a packed-int binary heap ((dist << shift) | node), or
  Dial's circular buckets when the largest weight is <= 128 and the graph
  is dense enough -- with an abort-to-heap guard if empty-bucket scanning
  ever runs long (e.g. a near-line graph), so worst cases stay heap-fast.
- Count and distance sum accumulate at settle time; the search stops as
  soon as every node is settled.
"""

import os
import sys
from heapq import heapify, heappop, heappush

_TR = bytes.maketrans(b" \n\r\t", b",,,,")


def parse(data):
    data = data.strip()
    if not data:
        return []
    if len(data) > 400000:
        try:
            from json import loads

            return loads(b"[" + data.translate(_TR) + b"]")
        except Exception:
            pass
    return list(map(int, data.split()))


def solve(ints):
    if not ints:
        return []
    idx = 1
    out = []
    for _ in range(ints[0]):
        n, m, s = ints[idx], ints[idx + 1], ints[idx + 2]
        idx += 3
        hubs = ints[idx:idx + s]
        idx += s
        end = idx + 3 * m
        us = ints[idx:end:3]
        vs = ints[idx + 1:end:3]
        ws = ints[idx + 2:end:3]
        idx = end

        maxw = max(ws) if ws else 0
        bits = maxw.bit_length()
        if bits < 20:
            bits = 20
        wmask = (1 << bits) - 1
        adj = [[] for _ in range(n)]
        for u, v, w in zip(us, vs, ws):
            if u != v:
                adj[u].append((v << bits) | w)

        inf = 1 << 62
        dist = [inf] * n
        cnt = 0
        tot = 0

        if maxw <= 128 and m >= 2 * n:
            # Dial's algorithm: circular buckets of width maxw + 1.
            width = maxw + 1
            buckets = [[] for _ in range(width)]
            for h in hubs:
                if dist[h]:
                    dist[h] = 0
                    buckets[0].append(h)
            cur = 0
            remaining = len(buckets[0])
            empty = 0
            empty_limit = 2 * n + 1024
            aborted = False
            while remaining and cnt < n:
                bucket = buckets[cur % width]
                if not bucket:
                    cur += 1
                    empty += 1
                    if empty > empty_limit:
                        aborted = True
                        break
                    continue
                while bucket:
                    u = bucket.pop()
                    remaining -= 1
                    if dist[u] != cur:
                        continue
                    cnt += 1
                    tot += cur
                    if cnt == n:
                        break
                    for e in adj[u]:
                        nd = cur + (e & wmask)
                        v = e >> bits
                        if nd < dist[v]:
                            dist[v] = nd
                            buckets[nd % width].append(v)
                            remaining += 1
                cur += 1
            if not aborted:
                out.append(f"{cnt} {tot}")
                continue
            # Fall through to the heap with the frontier rebuilt from the
            # buckets; settled nodes (dist < cur) are already counted.
            shift = n.bit_length()
            if shift < 13:
                shift = 13
            nmask = (1 << shift) - 1
            heap = []
            seen = bytearray(n)
            for bucket in buckets:
                for v in bucket:
                    dv = dist[v]
                    if dv >= cur and not seen[v]:
                        seen[v] = 1
                        heap.append((dv << shift) | v)
            heapify(heap)
        else:
            shift = n.bit_length()
            if shift < 13:
                shift = 13
            nmask = (1 << shift) - 1
            heap = []
            for h in hubs:
                if dist[h]:
                    dist[h] = 0
                    heap.append(h)
            heapify(heap)

        push = heappush
        pop = heappop
        while heap:
            code = pop(heap)
            d = code >> shift
            u = code & nmask
            if d != dist[u]:
                continue
            cnt += 1
            tot += d
            if cnt == n:
                break
            for e in adj[u]:
                nd = d + (e & wmask)
                v = e >> bits
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << shift) | v)
        out.append(f"{cnt} {tot}")
    return out


def main():
    argv = sys.argv
    if len(argv) > 1:
        with open(argv[1], "rb") as fh:
            lines = solve(parse(fh.read()))
        sys.stdout.write("\n".join(lines) + ("\n" if lines else ""))
        return

    data = b""
    if not sys.stdin.isatty():
        data = sys.stdin.buffer.read()
    if data.strip():
        lines = solve(parse(data))
        sys.stdout.write("\n".join(lines) + ("\n" if lines else ""))
        return

    # No stdin payload: read /input/<id>.in files, mirror to /output.
    try:
        names = sorted(f for f in os.listdir("/input") if f.endswith(".in"))
    except OSError:
        names = []
    all_lines = []
    for name in names:
        with open(os.path.join("/input", name), "rb") as fh:
            lines = solve(parse(fh.read()))
        all_lines.extend(lines)
        try:
            os.makedirs("/output", exist_ok=True)
            with open(os.path.join("/output", name[:-3] + ".out"), "w") as fh:
                fh.write("\n".join(lines) + ("\n" if lines else ""))
        except OSError:
            pass
    if all_lines:
        sys.stdout.write("\n".join(all_lines) + "\n")


if __name__ == "__main__":
    main()
