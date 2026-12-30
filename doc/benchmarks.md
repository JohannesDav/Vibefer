# Benchmark results

## Late December 2026 benchmarks

Each comparison runs a complete test of the same candidate on the same machine, once with the original genefer22 and once with this fork. Times include kernel compilation and proof generation for all GFN sizes.

- The original version was compiled from Gallot’s commit [`56905b2`](https://github.com/galloty/genefer22/commit/56905b2339b3fed056fc0c24d2e331d588d028bb) (genefer before the packed-digit changes). This fork was built from [`d7adb7e`](https://github.com/JohannesDav/Vibefer/tree/d7adb7e365588f11a6911985aa615157c257c92e).
- Both versions ran on Linux, one task at a time.
- Both versions ran Gallot’s Gerbicz–Li error check. This fork’s optional `--check-certificate` and `--check-tail` checks were off.
- Each subproject used the same candidate on every GPU, with a round base near PrimeGrid’s search range in November 2026, according to its [project status page](https://www.primegrid.com/server_status_subprojects.php). The bases were 620,000,000 for GFN-16, 520,000,000 for GFN-17-Mega, 100,000,000 for GFN-18, 30,000,000 for GFN-19, 8,000,000 for GFN-20, 2,800,000 for GFN-21 and 660,000 for GFN-22.

Results can differ noticeably between machines with the same GPU, depending for example on drivers, power limits and the rest of the system.

Each cell shows the time in seconds with the original version → with this fork (time saved). A dash means that comparison was not run.

| GPU | GFN-16 | GFN-17 | GFN-18 | GFN-19 |
|---|---:|---:|---:|---:|
| RTX 2080 Ti | 52.7 → 45.0 (14.7%) | 122.7 → 88.3 (28.0%) | 380.9 → 211.0 (44.6%) | 1472.3 → 599.1 (59.3%) |
| RTX 3090 | 41.4 → 28.3 (31.7%) | 109.7 → 67.5 (38.5%) | 316.9 → 179.7 (43.3%) | 1047.0 → 474.4 (54.7%) |
| RTX 4060 Ti | 42.9 → 34.2 (20.2%) | 111.6 → 67.0 (39.9%) | 352.2 → 184.7 (47.6%) | 1183.3 → 525.7 (55.6%) |
| RTX 5070 | 25.8 → 16.3 (36.9%) | 74.4 → 43.0 (42.1%) | 227.1 → 125.9 (44.5%) | 758.0 → 354.7 (53.2%) |
| RTX 5090 | 24.8 → 21.3 (14.3%) | 80.0 → 40.9 (48.8%) | 192.3 → 122.1 (36.5%) | 479.9 → 249.9 (47.9%) |

| GPU | GFN-20 | GFN-21 | GFN-22 | GFN-23 |
|---|---:|---:|---:|---:|
| RTX 3090 | 4261.4 → 1587.7 (62.7%) | 18824.5 → 6209.3 (67.0%) | — | — |
| RTX 4060 Ti | 4272.5 → 1686.4 (60.5%) | 21737.2 → 6197.9 (71.5%) | — | — |
| RTX 5070 | 2732.0 → 1112.0 (59.3%) | 11191.7 → 4006.0 (64.2%) | — | — |
| RTX 5090 | 1351.0 → 615.3 (54.5%) | 4944.3 → 1949.1 (60.6%) | 14650.3 → 5839.3 (60.1%) | — |

In every comparison, the two versions wrote identical proof files, and each proof passed Gallot’s certificate check.

### Same-machine comparison with CUDA

Each cell shows the time this OpenCL version saves as a percentage of the time the [CUDA version](https://github.com/JohannesDav/vibefer) saves, both compared with the original genefer22. **100% means both save the same amount of time.** Values above 100% mean OpenCL finished sooner.

Both versions ran on the same machine and shared the same genefer baseline.

| GPU | GFN-16 | GFN-17 | GFN-18 | GFN-19 | GFN-20 | GFN-21 | GFN-22 | GFN-23 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RTX 2080 Ti | 30% | 66% | 96% | 101% | — | — | — | — |
| RTX 3090 | 65% | 76% | 85% | 93% | 97% | 99% | — | — |
| RTX 4060 Ti | 39% | 82% | 92% | 97% | 98% | 100% | — | — |
| RTX 5070 | 100% | 99% | 96% | 100% | 99% | 100% | — | — |
| RTX 5090 | 34% | 81% | 61% | 79% | 88% | 93% | 97% | — |

## Early December 2026 benchmarks

These results were measured with an older version of Vibefer and are kept for reference. See the [late December benchmarks](#late-december-2026-benchmarks) for current results.

Each comparison runs a complete test of the same candidate on the same machine, once with the original genefer22 and once with this fork. Times include kernel compilation and proof generation for all GFN sizes.

- The original version was compiled from Gallot’s commit [`56905b2`](https://github.com/galloty/genefer22/commit/56905b2339b3fed056fc0c24d2e331d588d028bb) (genefer before the packed-digit changes). This fork was built from [`a121ee4`](https://github.com/JohannesDav/Vibefer/tree/a121ee4e9b01482dfafe04d0d5e6d86aa673e2bd).
- Both versions ran on Linux, one task at a time.
- Both versions ran Gallot’s Gerbicz–Li error check. This fork’s optional `--check-certificate` and `--check-tail` checks were off.
- Each subproject used the same candidate on every GPU, with a round base near PrimeGrid’s search range in November 2026, according to its [project status page](https://www.primegrid.com/server_status_subprojects.php). The bases were 620,000,000 for GFN-16, 520,000,000 for GFN-17-Mega, 100,000,000 for GFN-18, 30,000,000 for GFN-19, 8,000,000 for GFN-20, 2,800,000 for GFN-21 and 660,000 for GFN-22.

Results can differ noticeably between machines with the same GPU, depending for example on drivers, power limits and the rest of the system.

Each cell shows the time in seconds with the original version → with this fork (time saved). A dash means that comparison was not run.

| GPU | GFN-16 | GFN-17 | GFN-18 | GFN-19 |
|---|---:|---:|---:|---:|
| RTX 2080 Ti | 42.3 → 31.8 (24.7%) | 119.5 → 86.0 (28.1%) | 364.7 → 233.3 (36.0%) | 1417.2 → 679.6 (52.0%) |
| RTX 3090 | 40.8 → 33.9 (17.0%) | 106.2 → 71.0 (33.1%) | 305.8 → 190.6 (37.7%) | 1006.2 → 506.4 (49.7%) |
| RTX 4060 Ti | 39.7 → 29.5 (25.7%) | 115.2 → 79.3 (31.2%) | 362.7 → 215.2 (40.7%) | 1223.7 → 632.5 (48.3%) |
| RTX 5070 | 25.3 → 19.3 (23.6%) | 72.9 → 49.3 (32.5%) | 226.1 → 141.6 (37.4%) | 755.1 → 416.5 (44.8%) |
| RTX 5090 | 28.9 → 21.8 (24.8%) | 80.1 → 49.3 (38.4%) | 192.5 → 123.9 (35.6%) | 490.0 → 280.3 (42.8%) |

| GPU | GFN-20 | GFN-21 | GFN-22 | GFN-23 |
|---|---:|---:|---:|---:|
| RTX 3090 | 4120.6 → 1832.9 (55.5%) | 18432.8 → 7136.6 (61.3%) | — | — |
| RTX 4060 Ti | 4437.6 → 2041.5 (54.0%) | 22184.5 → 7543.3 (66.0%) | — | — |
| RTX 5070 | 2727.9 → 1301.8 (52.3%) | 11112.3 → 4563.3 (58.9%) | — | — |
| RTX 5090 | 1347.5 → 705.7 (47.6%) | 4998.2 → 2093.2 (58.1%) | 14620.2 → 6578.6 (55.0%) | — |

In every comparison, the two versions wrote identical proof files, and each proof passed Gallot’s certificate check.

### Same-machine comparison with CUDA (early December)

Each cell shows the time this OpenCL version saves as a percentage of the time the [CUDA version](https://github.com/JohannesDav/vibefer) saves, both compared with the original genefer22. **100% means both save the same amount of time.** Values above 100% mean OpenCL finished sooner.

Both versions ran on the same machine and shared the same genefer baseline.

| GPU | GFN-16 | GFN-17 | GFN-18 | GFN-19 | GFN-20 | GFN-21 | GFN-22 | GFN-23 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RTX 2080 Ti | 87% | 89% | 97% | 102% | — | — | — | — |
| RTX 3090 | 39% | 80% | 87% | 94% | 98% | 99% | — | — |
| RTX 4060 Ti | 66% | 80% | 94% | 98% | 97% | 99% | — | — |
| RTX 5070 | 91% | 103% | 100% | 100% | 100% | 101% | — | — |
| RTX 5090 | 55% | 68% | 64% | 76% | 85% | 97% | 98% | — |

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
| RTX 2080 Ti | 43.0 → 35.9 (16.5%) | 131.8 → 101.4 (23.1%) | 375.9 → 253.9 (32.5%) | 1501.3 → 842.3 (43.9%) |
| RTX 3090 | 47.1 → 38.7 (17.8%) | 122.7 → 91.7 (25.3%) | 298.6 → 208.2 (30.3%) | 985.3 → 580.8 (41.1%) |
| RTX 4060 Ti | 40.5 → 33.1 (18.3%) | 117.5 → 89.7 (23.7%) | 353.6 → 232.4 (34.3%) | 1209.6 → 720.1 (40.5%) |
| RTX 5070 | 35.2 → 29.7 (15.6%) | 73.7 → 58.3 (20.9%) | 240.7 → 166.9 (30.7%) | 834.8 → 500.1 (40.1%) |
| RTX 5090 | 30.0 → 26.5 (11.7%) | 86.2 → 70.0 (18.8%) | 137.9 → 110.8 (19.6%) | 383.6 → 261.1 (32.0%) |

| GPU | GFN-20 | GFN-21 | GFN-22 | GFN-23 |
|---|---:|---:|---:|---:|
| RTX 3090 | 4043.6 → 2007.6 (50.4%) | — | — | — |
| RTX 4060 Ti | 4376.0 → 2282.6 (47.8%) | — | — | — |
| RTX 5070 | 3017.9 → 1594.2 (47.2%) | — | — | — |
| RTX 5090 | 1378.7 → 870.9 (36.8%) | 5308.9 → 2547.7 (52.0%) | 15157.8 → 7961.4 (47.5%) | — |

In every comparison, the two versions wrote identical proof files, and each proof passed Gallot’s certificate check.
