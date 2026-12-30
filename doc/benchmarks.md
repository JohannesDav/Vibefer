# Benchmark results

## Late December 2026 benchmarks

Each comparison runs a complete test of the same candidate on the same machine, once with the original genefer22 and once with this fork. Times include kernel compilation and proof generation for all GFN sizes.

- The original version was compiled from Gallot’s commit [`56905b2`](https://github.com/galloty/genefer22/commit/56905b2339b3fed056fc0c24d2e331d588d028bb) (genefer before the packed-digit changes). This fork was built from [`ad931ed`](https://github.com/JohannesDav/Vibefer/tree/ad931ed622fd850edb22b0b272c727d7acb0b719).
- Both versions ran on Linux, one task at a time.
- Both versions ran Gallot’s Gerbicz–Li error check. This fork’s optional `--check-certificate` and `--check-tail` checks were off.
- Each subproject used the same candidate on every GPU, with a round base near PrimeGrid’s search range in November 2026, according to its [project status page](https://www.primegrid.com/server_status_subprojects.php). The bases were 620,000,000 for GFN-16, 520,000,000 for GFN-17-Mega, 100,000,000 for GFN-18, 30,000,000 for GFN-19, 8,000,000 for GFN-20, 2,800,000 for GFN-21, 660,000 for GFN-22 and 200,000 for GFN-23.

Results can differ noticeably between machines with the same GPU, depending for example on drivers, power limits and the rest of the system.

Each cell shows the time in seconds with the original version → with this fork (time saved). A dash means that comparison was not run.

| GPU | GFN-16 | GFN-17 | GFN-18 | GFN-19 |
|---|---:|---:|---:|---:|
| GTX 1080 Ti | 104.6 → 69.2 (33.9%) | 288.2 → 206.0 (28.5%) | 1446.2 → 561.3 (61.2%) | 4740.3 → 2289.2 (51.7%) |
| RTX 2080 Ti | 52.7 → 26.7 (49.4%) | 122.7 → 70.6 (42.4%) | 380.9 → 203.5 (46.6%) | 1472.3 → 607.2 (58.8%) |
| RTX 3060 12GB | 58.9 → 28.9 (50.9%) | 175.0 → 89.1 (49.1%) | 692.0 → 294.9 (57.4%) | 2591.7 → 1077.8 (58.4%) |
| RTX 3090 | 41.4 → 21.1 (49.0%) | 109.7 → 54.5 (50.3%) | 316.9 → 155.3 (51.0%) | 1047.0 → 432.9 (58.7%) |
| RTX 4060 Ti 16GB | 42.9 → 20.5 (52.3%) | 111.6 → 57.2 (48.8%) | 352.2 → 169.6 (51.8%) | 1183.3 → 503.2 (57.5%) |
| RTX 4090 | 29.2 → 14.8 (49.2%) | 67.8 → 35.2 (48.1%) | 174.7 → 83.4 (52.2%) | 467.0 → 217.2 (53.5%) |
| RTX 5070 | 25.8 → 16.3 (36.9%) | 74.4 → 42.7 (42.6%) | 227.1 → 122.0 (46.3%) | 758.0 → 354.4 (53.2%) |
| RTX 5090 | 24.8 → 14.3 (42.4%) | 80.0 → 31.8 (60.2%) | 192.3 → 76.4 (60.3%) | 479.9 → 189.2 (60.6%) |

| GPU | GFN-20 | GFN-21 | GFN-22 | GFN-23 |
|---|---:|---:|---:|---:|
| GTX 1080 Ti | 16838.2 → 7152.8 (57.5%) | — | — | — |
| RTX 2080 Ti | 6313.1 → 2436.2 (61.4%) | — | — | — |
| RTX 3060 12GB | 9651.9 → 4110.2 (57.4%) | — | — | — |
| RTX 3090 | 4261.4 → 1512.3 (64.5%) | 18824.5 → 6037.3 (67.9%) | — | — |
| RTX 4060 Ti 16GB | 4272.5 → 1627.4 (61.9%) | 21737.2 → 6160.5 (71.7%) | — | — |
| RTX 4090 | 1485.0 → 632.0 (57.4%) | 5796.0 → 2183.5 (62.3%) | 20774.4 → 7074.2 (65.9%) | — |
| RTX 5070 | 2732.0 → 1099.4 (59.8%) | 11191.7 → 4002.6 (64.2%) | 32952.6 → 14049.0 (57.4%) | — |
| RTX 5090 | 1351.0 → 515.9 (61.8%) | 4944.3 → 1726.0 (65.1%) | 14650.3 → 5579.0 (61.9%) | 48995.2 → 20479.1 (58.2%) |

In every comparison, the two versions wrote identical proof files, and each proof passed Gallot’s certificate check.

## Early December 2026 benchmarks

These results were measured with an older version of Vibefer and are kept for reference. See the [late December benchmarks](#late-december-2026-benchmarks) for current results.

Each comparison runs a complete test of the same candidate on the same machine, once with the original genefer22 and once with this fork. Times include kernel compilation and proof generation for all GFN sizes.

- The original version was compiled from Gallot’s commit [`56905b2`](https://github.com/galloty/genefer22/commit/56905b2339b3fed056fc0c24d2e331d588d028bb) (genefer before the packed-digit changes). This fork was built from [`4695696`](https://github.com/JohannesDav/Vibefer/tree/4695696bf6d4607d55430817ae853034367f7dcd).
- Both versions ran on Linux, one task at a time.
- Both versions ran Gallot’s Gerbicz–Li error check. This fork’s optional `--check-certificate` and `--check-tail` checks were off.
- Each subproject used the same candidate on every GPU, with a round base near PrimeGrid’s search range in November 2026, according to its [project status page](https://www.primegrid.com/server_status_subprojects.php). The bases were 620,000,000 for GFN-16, 520,000,000 for GFN-17-Mega, 100,000,000 for GFN-18, 30,000,000 for GFN-19, 8,000,000 for GFN-20, 2,800,000 for GFN-21, 660,000 for GFN-22 and 200,000 for GFN-23.

Results can differ noticeably between machines with the same GPU, depending for example on drivers, power limits and the rest of the system.

Each cell shows the time in seconds with the original version → with this fork (time saved). A dash means that comparison was not run.

| GPU | GFN-16 | GFN-17 | GFN-18 | GFN-19 |
|---|---:|---:|---:|---:|
| GTX 1080 Ti | 108.6 → 76.5 (29.5%) | 277.6 → 216.5 (22.0%) | 1469.7 → 825.1 (43.9%) | 4878.5 → 2807.1 (42.5%) |
| RTX 2080 Ti | 42.3 → 30.3 (28.4%) | 119.5 → 81.9 (31.5%) | 364.7 → 229.7 (37.0%) | 1417.2 → 694.2 (51.0%) |
| RTX 3060 12GB | 56.8 → 32.9 (42.1%) | 172.1 → 103.4 (39.9%) | 676.6 → 335.3 (50.5%) | 2564.8 → 1336.4 (47.9%) |
| RTX 3090 | 40.8 → 23.1 (43.3%) | 106.2 → 62.0 (41.6%) | 305.8 → 173.0 (43.4%) | 1006.2 → 476.1 (52.7%) |
| RTX 4060 Ti 16GB | 39.7 → 24.2 (39.0%) | 115.2 → 70.1 (39.2%) | 362.7 → 206.4 (43.1%) | 1223.7 → 618.7 (49.4%) |
| RTX 4090 | 41.3 → 17.1 (58.5%) | 80.0 → 40.3 (49.6%) | 183.7 → 105.9 (42.3%) | 473.5 → 262.4 (44.6%) |
| RTX 5070 | 25.3 → 18.7 (26.1%) | 72.9 → 50.0 (31.4%) | 226.1 → 141.2 (37.5%) | 755.1 → 416.4 (44.9%) |
| RTX 5090 | 28.9 → 15.9 (45.2%) | 80.1 → 34.9 (56.5%) | 192.5 → 85.9 (55.4%) | 490.0 → 214.9 (56.2%) |

| GPU | GFN-20 | GFN-21 | GFN-22 | GFN-23 |
|---|---:|---:|---:|---:|
| GTX 1080 Ti | 17229.1 → 8061.5 (53.2%) | — | — | — |
| RTX 2080 Ti | 6206.8 → 3035.3 (51.1%) | — | — | — |
| RTX 3060 12GB | 9568.2 → 4600.1 (51.9%) | — | — | — |
| RTX 3090 | 4120.6 → 1775.5 (56.9%) | 18432.8 → 7013.7 (62.0%) | — | — |
| RTX 4060 Ti 16GB | 4437.6 → 1975.2 (55.5%) | 22184.5 → 7384.3 (66.7%) | — | — |
| RTX 4090 | 1494.6 → 750.6 (49.8%) | 5735.4 → 2523.7 (56.0%) | 20032.0 → 8015.7 (60.0%) | — |
| RTX 5070 | 2727.9 → 1294.9 (52.5%) | 11112.3 → 4620.6 (58.4%) | 32377.9 → 16202.1 (50.0%) | — |
| RTX 5090 | 1347.5 → 590.9 (56.1%) | 4998.2 → 2003.7 (59.9%) | 14620.2 → 6388.8 (56.3%) | 56692.1 → 21820.6 (61.5%) |

In every comparison, the two versions wrote identical proof files, and each proof passed Gallot’s certificate check.

## November 2026 benchmarks

These results were measured with an older version of Vibefer and are kept for reference. See the [late December benchmarks](#late-december-2026-benchmarks) for current results.

Each comparison runs a complete test of the same candidate on the same machine, once with the original genefer22 and once with this fork. Times include proof generation.

- The original version was compiled from Gallot’s commit `56905b2339b3fed056fc0c24d2e331d588d028bb`.
- Both versions ran Gallot’s Gerbicz–Li error check. This fork’s optional `--check-certificate` and `--check-tail` checks were off.
- We used the same bases as in the [late December benchmarks](#late-december-2026-benchmarks).

Each cell shows the time in seconds with the original version → with this fork (time saved). A dash means we skipped that comparison because of the time and cost involved, not because the combination is unsupported.

Times are for a complete test, as a PrimeGrid task would run it. For GFN-16 and GFN-17, they include compiling the kernels specific to the candidate's base, which each new task requires. For larger sizes, this compilation takes under 1% of the test time and is not included.

| GPU | GFN-16 | GFN-17 | GFN-18 | GFN-19 |
|---|---:|---:|---:|---:|
| GTX 1080 Ti | 117.8 → 93.0 (21.1%) | 334.0 → 265.3 (20.6%) | 1612.9 → 1070.7 (33.6%) | 5369.4 → 3946.7 (26.5%) |
| RTX 2060 | 58.2 → 45.9 (21.1%) | 186.4 → 148.1 (20.5%) | — | — |
| RTX 2080 Ti | 40.7 → 32.0 (21.4%) | 119.0 → 88.9 (25.3%) | 366.9 → 247.8 (32.5%) | 1519.5 → 815.8 (46.3%) |
| RTX 3060 12GB | 57.4 → 39.0 (32.1%) | 171.6 → 118.8 (30.8%) | 663.6 → 375.0 (43.5%) | 2830.1 → 1594.6 (43.7%) |
| RTX 3070 | 46.7 → 29.8 (36.2%) | 140.2 → 94.1 (32.9%) | 442.6 → 251.0 (43.3%) | — |
| RTX 3080 | 48.7 → 33.6 (31.0%) | 137.6 → 95.9 (30.3%) | — | — |
| RTX 3090 | 48.0 → 32.2 (32.9%) | 136.9 → 89.0 (35.0%) | 372.4 → 222.6 (40.2%) | 1464.2 → 746.2 (49.0%) |
| RTX 4060 Ti 16GB | 39.7 → 28.1 (29.2%) | 126.3 → 87.3 (30.9%) | 354.9 → 215.4 (39.3%) | 1183.2 → 683.9 (42.2%) |
| RTX 4070 | 38.9 → 25.3 (35.0%) | 107.3 → 74.5 (30.6%) | — | 945.8 → 542.3 (42.7%) |
| RTX 4090 | 41.1 → 18.8 (54.3%) | 81.1 → 42.9 (47.1%) | 166.7 → 92.4 (44.6%) | 451.5 → 263.3 (41.7%) |
| RTX 5070 | 35.4 → 21.4 (39.5%) | 77.2 → 57.8 (25.1%) | 241.6 → 159.4 (34.0%) | 844.0 → 499.9 (40.8%) |
| RTX 5080 | 46.9 → 19.6 (58.2%) | 91.8 → 50.1 (45.4%) | — | — |
| RTX 5090 | 37.2 → 17.6 (52.7%) | 80.4 → 39.9 (50.4%) | 159.7 → 86.9 (45.6%) | 361.3 → 234.5 (35.1%) |
| Tesla V100 | 58.6 → 40.7 (30.5%) | 146.9 → 95.1 (35.3%) | — | — |

| GPU | GFN-20 | GFN-21 | GFN-22 | GFN-23 |
|---|---:|---:|---:|---:|
| GTX 1080 Ti | 19710.0 → 12210.6 (38.0%) | — | — | — |
| RTX 2080 Ti | 6336.9 → 3167.4 (50.0%) | — | — | — |
| RTX 3060 12GB | 9483.9 → 5087.8 (46.4%) | — | — | — |
| RTX 3080 | 7412.5 → 3771.5 (49.1%) | — | — | — |
| RTX 3090 | 4431.6 → 2135.7 (51.8%) | 31500.4 → 12147.2 (61.4%) | — | — |
| RTX 4060 Ti 16GB | 4419.9 → 2222.5 (49.7%) | 22186.9 → 8769.6 (60.5%) | — | — |
| RTX 4090 | 1580.7 → 854.8 (45.9%) | 5605.7 → 2735.0 (51.2%) | 19801.8 → 8631.3 (56.4%) | — |
| RTX 5070 | 3083.0 → 1616.4 (47.6%) | 13223.3 → 5761.2 (56.4%) | 31519.1 → 17686.4 (43.9%) | — |
| RTX 5080 | — | 9268.6 → 3894.3 (58.0%) | — | — |
| RTX 5090 | 1122.6 → 669.2 (40.4%) | 5304.4 → 2306.2 (56.5%) | 14611.3 → 6840.8 (53.2%) | 57558.0 → 35417.3 (38.5%) |

In every comparison, the two versions wrote identical proof files, and each proof passed Gallot’s certificate check.
