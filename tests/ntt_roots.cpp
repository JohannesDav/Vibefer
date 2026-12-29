// Work in exponents of a primitive 2N-th root to check the entire table,
// including the mirrored half used by the ordinary transform.
#include "ntt_roots.h"
#include <iostream>
#include <stdexcept>

namespace {
constexpr std::size_t n = 1 << 16;
struct exponent {
    std::size_t value;
    exponent(std::size_t x = 0) : value(x) {}
    static exponent primroot_n(std::size_t order) { return 2 * n / order; }
    exponent mul(exponent b) const { return (value + b.value) % (2 * n); }
};

struct oracle {
    void writeMemory_w(const exponent *table, std::size_t index) const {
        if (index != 2)
            throw std::runtime_error("Wrong field");
        for (std::size_t s = 1; s < n / 2; s *= 2) {
            for (std::size_t j = 0; j < s; ++j) {
                std::size_t reversed = 0;
                for (std::size_t bit = 1; bit < s; bit *= 2)
                    reversed = 2 * reversed + ((j & bit) != 0);
                const auto expected = (2 * reversed + 1) * (n / (2 * s));
                if (table[s + j].value != expected || table[n / 2 + 2 * s - j - 1].value != expected)
                    throw std::runtime_error("Wrong transform root");
            }
        }
    }
};
} // namespace

int main() {
    oracle test;
    ntt_roots::write<exponent>(test, n, 2);
    std::cout << "PASS: forward and inverse transform roots\n";
}
