#pragma once
#include <cstddef>
#include <memory>

namespace ntt_roots {
// Stage s stores r_s^(1 + 2*bitreverse(j, log2(s))) at s+j, where
// r_s has order 4s. For j < h, moving from j to h+j adds s/h to
// the exponent. Its multiplier r_s^(s/h) is the earlier entry r_h.
template <class Word, class Root, class Multiply>
void build(Word *roots, std::size_t size, Root root, Multiply multiply) {
    for (std::size_t s = 1; s < size / 2; s *= 2) {
        roots[s] = root(4 * s);
        for (std::size_t h = 1; h < s; h *= 2) {
            const Word step = roots[h];
            for (std::size_t j = 0; j < h; ++j)
                roots[s + h + j] = multiply(roots[s + j], step);
        }
    }
}

template <class Field, class Engine>
void write(Engine &engine, std::size_t size, std::size_t index) {
    std::unique_ptr<Field[]> roots(new Field[size]);
    roots[0] = roots[size / 2] = Field(0);
    build(roots.get(), size, Field::primroot_n, [](Field a, Field b) { return a.mul(b); });
    for (std::size_t s = 1; s < size / 2; s *= 2)
        for (std::size_t j = 0; j < s; ++j)
            roots[size / 2 + 2 * s - 1 - j] = roots[s + j];
    engine.writeMemory_w(roots.get(), index);
}
} // namespace ntt_roots
