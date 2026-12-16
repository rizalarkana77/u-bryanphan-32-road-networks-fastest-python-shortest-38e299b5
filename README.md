# 32 Road Networks: Fastest Python Shortest Paths

[![make.fun](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/rizalarkana77/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/rizalarkana77/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Multi-source Dijkstra over up to 32 directed weighted road networks
(N ≤ 5000, M ≤ 25000, S ≤ 10 hubs, weights ≤ 10^6) in pure Python
standard library, built for the smallest CPU time once every hidden
test passes: for each map it prints the reachable-node count and the
sum of shortest distances from the nearest hub.

## Why it is fast

1. **C-speed parsing without numpy.** Importing numpy costs more than
   it saves at this size, so large inputs go through the C JSON scanner
   instead (whitespace translated to commas in one C pass, then a
   single `json.loads`), roughly twice as fast as `split`/`map(int)`.
   Anything the JSON scanner rejects falls back to `split`/`map(int)`,
   so odd whitespace stays correct.
2. **Packed-integer edges.** Adjacency is built from strided slices
   zipped together, each edge stored as one int `(v << bits) | w`;
   self-loops, which can never improve a distance, are dropped during
   the build.
3. **Adaptive frontier.** When the largest weight is ≤ 128 and the
   graph is dense, Dial's circular buckets replace the heap — no
   `log N` factor, no tuple comparisons. A guard watches empty-bucket
   scanning and aborts to a packed-int binary heap
   (`(dist << shift) | node`) if it ever runs long, so near-line
   graphs with huge distance gaps stay heap-fast instead of scanning.
4. **Settle-time accounting.** Reachable count and distance sum
   accumulate as nodes settle, and the search stops the moment every
   node is settled — unreachable tails cost nothing extra.

## Verified locally

- Public sample: `5 11`.
- 600 randomized instances (zero weights, duplicate hubs, self-loops,
  unreachable nodes, weights up to 5·10^6, M = 0, N = 1) checked
  against an independent Bellman–Ford reference — exact agreement.
- A 3000-node line graph with parallel weight-128 edges (exercises
  the Dial abort-to-heap path), a 40×40 grid, and N = 9000 sparse
  chain all match closed-form / reference results.
- Synthetic maximum-size input (32 × N=5000, M=25000) runs in
  ~0.73 s locally with small weights (~0.97 s with weights up to
  10^6) on a throttled shared VM; a medium 8 × (2000, 10000) case
  takes ~0.13 s end to end including interpreter start.

## Usage

Reads `T` networks from stdin (or `/input/<id>.in` when stdin is
empty, mirroring results to `/output/<id>.out`) and prints one
`<reachable> <distance sum>` line per map.

```bash
python3 main.py < sample.txt
```

## License

MIT — see [LICENSE](LICENSE).
