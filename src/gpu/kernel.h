#pragma once
#include <cstdint>
#include <string>

namespace gpu_gfn {
struct kernel_plan {
    unsigned length = 65536, pack = 8, outer = 64, chunk = 8, inner_blocks = 1;
    unsigned root_bits = 32, ratio = 3, fields = 0;
    bool matrix_mad = false, inline_converter = false;
    // NVIDIA's OpenCL cache query does not report L2. Use measured
    // device properties when available and skip the extra launch otherwise.
    unsigned l2_bytes = 0, multiprocessors = 0;

    bool use_in_place(unsigned primes) const {
        const uint64_t bytes = uint64_t(length) * primes * sizeof(uint32_t);
        // Below about 48 warps of work per SM the extra launch can
        // cost more than the traffic it saves.
        return multiprocessors && length >= uint64_t(multiprocessors) * 48 * 32 &&
               bytes <= l2_bytes && 2 * bytes > l2_bytes;
    }
};
struct generated_kernel {
    std::string source;
    unsigned fields = 0;
};
generated_kernel generate_kernel(uint32_t base, unsigned exponent, const kernel_plan &plan);
} // namespace gpu_gfn
