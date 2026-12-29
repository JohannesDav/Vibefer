#pragma once
#include "parameters.h"

namespace cuda_gfn {
// A packed digit is much smaller than the coefficient it came from. Recover
// it in a prefix of the fields, then extend it to the rest. An empty prefix
// leaves the original full-width converter and its scales unchanged.
struct digit_projection {
    unsigned fields = 0;
    std::vector<integer> encode, encodeq, tail, unit, coefficient, radix, shift;
    std::vector<std::vector<integer>> quotient, extension;
};

inline digit_projection project_digits(const packed_parameters &a) {
    const integer R = integer(1) << 32, D = R / 4;
    digit_projection out;
    integer A = 1, deficit = 0;
    // For z_i in [0,p_i) representing digit/(A/p_i), rounding sum(z_i)/D
    // gives the CRT rank if |digit|/A + sum((D-p_i)/D) < 1/2.
    for (const integer &p : a.primes) {
        A *= p;
        deficit += D - p;
        ++out.fields;
        if (2 * (a.ratio * a.radix * D + deficit * A) < D * A)
            break;
    }
    if (out.fields == a.fields)
        return {};

    // Include the CRT rank term as one more cofactor with multiplier -m.
    // Q and J are exactly the original fixed-point quotients, before splitting
    // whole and fractional parts. Only the low two words of J enter the carry.
    std::vector<integer> Q;
    for (unsigned i = 0; i <= a.fields; ++i) {
        const integer &H = i == a.fields ? a.modulus : a.cofactors[i];
        Q.push_back(nearest(R * H, a.radix));
        out.tail.push_back(mod(nearest(R * H, a.radix * a.radix), R * R));
    }
    for (unsigned i = 0; i < out.fields; ++i) {
        const integer &p = a.primes[i];
        const integer scale = inverse(A / p, p);
        out.encode.push_back(scale);
        out.encodeq.push_back(scale * R / p);
        out.unit.push_back(centered(R, p));
        out.coefficient.push_back(centered(R * scale * a.cofactors[i], p));
        out.radix.push_back(centered(R * scale * a.radix, p));
        out.shift.push_back(centered(R * scale, p));

        std::vector<integer> row;
        integer bound = R / 2 + a.maximum_carry * magnitude(out.unit.back());
        for (unsigned j = 0; j <= a.fields; ++j) {
            row.push_back(centered(Q[j], p));
            const integer limit = j == a.fields ? integer((a.fields + 1) / 2) : integer(a.primes[j] / 2);
            bound += limit * magnitude(row.back());
        }
        // All partial sums fit int64. Signed Montgomery reduction then
        // gives |W| < (5/4 + 1/2)p, including the shifted carry.
        if (4 * bound >= 5 * p * R)
            return {};
        out.quotient.push_back(std::move(row));
    }
    for (unsigned i = out.fields; i < a.fields; ++i) {
        const integer &p = a.primes[i];
        std::vector<integer> row;
        integer bound = 0;
        for (unsigned j = 0; j < out.fields; ++j) {
            row.push_back(centered(R * (A / a.primes[j]), p));
            bound += a.primes[j] * magnitude(row.back());
        }
        row.push_back(centered(R * A, p));
        bound += out.fields * magnitude(row.back());
        if (bound >= 2 * p * R) // pg_redc, also strictly below 2^63
            return {};
        out.extension.push_back(std::move(row));
    }
    return out;
}
} // namespace cuda_gfn
