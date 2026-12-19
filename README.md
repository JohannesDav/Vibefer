# Vibefer (OpenCL)

### An experimental vibe-coded fork of genefer with speedups for NVIDIA GPUs

Based on Yves Gallot’s work in [genefer](https://github.com/galloty/genefer22). This fork is unofficial, and not affiliated with or endorsed by Yves Gallot or PrimeGrid.

**Warning:** all changes in this fork were written by AI and have not been independently reviewed.

PrimeGrid uses genefer to test numbers of the form b<sup>2<sup>n</sup></sup> + 1 (generalized Fermat numbers) for primality. Vibefer changes only the GPU version, and only on NVIDIA cards. It targets PrimeGrid’s GFN-16 to GFN-23 subprojects, where n is 16 to 23. The test itself, the proofs and the error checks are all Gallot’s work. This fork only changes how the arithmetic runs on the GPU (see [exactness and fallbacks](#exactness-and-fallbacks)).

On the NVIDIA cards we tested, complete tests ran **1.2 to 2.9 times as fast** with this fork.

| GPU | GFN-16 | GFN-17 | GFN-18 | GFN-19 | GFN-20 | GFN-21 | GFN-22 | GFN-23 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RTX 2080 Ti | 1.3× | 1.4× | 1.6× | 2.1× | — | — | — | — |
| RTX 3090 | 1.2× | 1.5× | 1.6× | 2.0× | 2.2× | 2.6× | — | — |
| RTX 4060 Ti | 1.3× | 1.5× | 1.7× | 1.9× | 2.2× | 2.9× | — | — |
| RTX 5070 | 1.3× | 1.5× | 1.6× | 1.8× | 2.1× | 2.4× | — | — |
| RTX 5090 | 1.3× | 1.6× | 1.6× | 1.7× | 1.9× | 2.4× | 2.2× | — |

Speedup for one complete test compared with [`56905b2`](https://github.com/galloty/genefer22/commit/56905b2339b3fed056fc0c24d2e331d588d028bb) (genefer before the packed-digit changes). A dash means that comparison was not run. See the [full benchmark results](doc/benchmarks.md) for more details.

The same optimizations are also available as a [CUDA version](https://github.com/JohannesDav/vibefer). On many of the GPUs and GFN sizes we tested, this OpenCL version is nearly as fast. On others, the CUDA version is faster ([comparison](doc/benchmarks.md#same-machine-comparison-with-cuda)).

## What changed

Most of a test is spent squaring a very large number millions of times. Genefer stores the number as a list of base-b digits and squares it with number-theoretic transforms (an exact, integer counterpart of the FFT) computed modulo two or three primes. It then combines those results into the exact answer with the Chinese remainder theorem.

This fork changes how that squaring runs on NVIDIA GPUs:

- **Packed-digit squaring.** Several consecutive base-b digits (up to 16) are combined into each transform element, so the transform is that many times shorter. The elements are larger, so more primes are needed to recover the exact result. The number of primes is chosen for each candidate from a worst-case bound. [Viktor Krapivensky](https://arxiv.org/abs/2011.11524) describes a similar idea for decimal multiplication.
- **Alternative three-prime arithmetic.** On some GPUs, mostly for GFN-16 and GFN-17, it is faster to keep Gallot’s transform but use three primes just below 2<sup>30</sup>. These leave room in 32-bit words to postpone modular reductions, using [David Harvey’s technique](https://arxiv.org/abs/1205.2926) for faster number-theoretic transforms.
- **Settings for each GPU.** The program picks the fastest settings measured on [many GPU models](doc/calibrated-gpus.md), using the closest match for other cards.
- **Regular queue flushes.** The program sends queued work to the GPU every eight squarings, instead of leaving that to the driver.

## Exactness and fallbacks

None of these changes trade accuracy for speed. Before using an optimization for a candidate, the program checks worst-case bounds showing that every intermediate value stays within the range the arithmetic can represent exactly. Two-prime arithmetic is only used below Gallot’s own limit for it.

The arithmetic stays exact, so each test gives the same result and writes the same proof file as the original version. The proof files also matched in every benchmark comparison.

If a check fails, the program falls back to a version without the performance optimizations. It also uses that version on non-NVIDIA GPUs, for GFN sizes outside 16–23, or if the optimized code cannot start.

Every test still runs Gallot’s Gerbicz–Li error check. Two [optional checks](doc/opencl.md#optional-extra-checks) can also verify the finished result with his original code.

## Building and running

See [building and installing](doc/opencl.md) for build instructions and how to use this version with BOINC, including step-by-step instructions for [Ubuntu](doc/opencl.md#step-by-step-on-ubuntu) and [Windows 11](doc/opencl.md#step-by-step-on-windows-11).

The executable, `vibeferg`, takes the same options as Gallot’s GPU version, plus two optional check flags. For example, this tests 28000000<sup>2<sup>19</sup></sup> + 1 and writes the proof to `candidate.proof`:

```sh
./build/vibeferg -n 19 -b 28000000 -p -f candidate
```

PrimeGrid does not distribute this version, so using it for PrimeGrid work means setting up BOINC to run it yourself.

## Contributing

Contributions are very welcome, for example:

- **Settings for more NVIDIA GPUs.** If your card isn’t in the [list of calibrated GPUs](doc/calibrated-gpus.md), you can [calibrate it](doc/opencl.md#calibrating-another-gpu) and submit the resulting profile.
- **Support for other GPUs.** AMD, Intel and Apple GPUs still run Gallot’s original code, so porting the optimizations to them would be a great next step. Pull requests are much appreciated.
- **Optimizations.** They shouldn't compromise correctness guarantees, and should make Vibefer faster across the board, not just on specific GPUs, sizes or bases.
