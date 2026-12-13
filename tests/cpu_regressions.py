#!/usr/bin/env python3
"""Known answers and failure regressions for the Linux CPU executables."""

import argparse
from functools import lru_cache
import os
from pathlib import Path
import pty
import re
import resource
import select
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import zlib
import time


PRIME = 1534
COMPOSITE = 1538


def command(executable, base, mode):
    return [str(executable), mode, "-n", "12", "-b", str(base),
            "-f", "candidate", "-t", "1"]


def run(args, work, **kwargs):
    return subprocess.run(args, cwd=work, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, timeout=120, **kwargs)


def verdict(work, base, expected):
    results = (work / "results.txt").read_text()
    lines = [line for line in results.splitlines() if line.startswith(f"{base}^{{2^12}} + 1 is ")]
    assert len(lines) == 1 and re.match(rf".+ is {expected}\b", lines[0]), results
    return results, lines[0]


def known_answers(executable, oracle, root):
    @lru_cache(maxsize=None)
    def residue(base, witness, divisor=1):
        text = subprocess.check_output(
            [str(oracle), str(base), str(witness), str(divisor)], text=True, timeout=60)
        is_one, low64 = text.split()
        return is_one == "1", int(low64, 16)

    for base in (PRIME, COMPOSITE):
        is_prime = base == PRIME
        is_prp, low64 = residue(base, 2)
        assert is_prp == is_prime
        for mode in ("-p", "-q", "-e"):
            work = root / f"{base}{mode}"
            work.mkdir()
            result = run(command(executable, base, mode), work)
            assert result.returncode == 0, result.stdout
            expected = ("prime" if mode == "-e" else "a probable prime") if is_prime else "composite"
            results, line = verdict(work, base, expected)
            if mode == "-p":
                assert (work / "candidate.proof").stat().st_size > 0
            if mode != "-e" and not is_prime:
                assert f"res64 = {low64:016X}" in line, line
            if mode == "-e":
                # Deterministic mode reports witness comparisons, not res64.
                witnesses = re.findall(r"^(\d+)\^\{\(N - 1\)(?:/(\d+))?\} (!?=) 1\.$",
                                       results, re.M)
                assert witnesses
                for witness, divisor, comparison in witnesses:
                    is_one, _ = residue(base, int(witness), int(divisor or 1))
                    assert is_one == (comparison == "="), (base, witness, divisor, comparison)
            print(f"PASS known answer {base} {mode}", flush=True)


def numeric_options(executable, root):
    for index, args in enumerate((["--nthreads", "8"], ["--nthreads8"], ["--nthreads=8"])):
        work = root / f"threads-option-{index}"
        work.mkdir()
        # The thread pool spin-waits, so a full calculation oversubscribes small CI runners.
        # Have glibc fill fresh allocations with 0x01 (Pass1) to expose uninitialized worker slots.
        checkpoint_fixture(executable, work, "-q", options=args + ["-x", "sse2"],
                           startup_marker=b"8 thread(s)", env=dict(os.environ, MALLOC_PERTURB_="254"))
    for args in (["--device", "1"], ["--device1"], ["--device=1"]):
        result = run([str(executable), *args], root)
        assert result.returncode == 0, result.stdout
    for args, option in (
        (["-d", "-1"], "--device"), (["--device=q"], "--device"), (["--device="], "--device"),
        (["--nthreads=-2"], "--nthreads"), (["--nthreads8x"], "--nthreads"), (["--nthreads"], "--nthreads"),
    ):
        result = run([str(executable), *args], root)
        assert result.returncode == 1 and f"{option} requires a non-negative integer" in result.stdout, result.stdout
    print("PASS numeric device and thread options", flush=True)


def checkpoint_fixture(executable, work, mode="-e", base=COMPOSITE, failure=False,
                       context=None, options=(), startup_marker=b"thread(s)", env=None):
    # A terminal makes the application's startup line visible before exit.
    master, terminal = pty.openpty()
    try:
        process = subprocess.Popen(command(executable, base, mode) + list(options), cwd=work,
                                   stdout=terminal, stderr=terminal, env=env)
        os.close(terminal)
        terminal = None
        try:
            output = bytearray()
            deadline = time.monotonic() + 10
            while startup_marker not in output:
                remaining = max(0, deadline - time.monotonic())
                assert select.select([master], [], [], remaining)[0], output
                output.extend(os.read(master, 4096))
            process.send_signal(signal.SIGINT)
            status = process.wait(timeout=10)
            assert status == (1 if failure else 2), (status, output)
            if failure:
                while b"cannot open file" not in output:
                    assert select.select([master], [], [], 1)[0], output
                    output.extend(os.read(master, 4096))
                return
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
    finally:
        if terminal is not None:
            os.close(terminal)
        os.close(master)
    if context is None:
        context = "candidate.ctxp" if mode == "-e" else "candidate.ctx"
    return (work / context).read_bytes()


def checkpoint_recovery(executable, root):
    work = root / "interrupted"
    work.mkdir()
    fixture = checkpoint_fixture(executable, work)
    damaged = fixture[:-1] + bytes([fixture[-1] ^ 1])
    for label, base, data, backup, rejection in (
        ("wrong-candidate", PRIME, fixture, False, "invalid context"),
        ("bad-checksum", COMPOSITE, damaged, False, "bad file (crc32)"),
        ("use-backup", COMPOSITE, damaged, True, "bad file (crc32)"),
    ):
        work = root / label
        work.mkdir()
        (work / "candidate.ctxp").write_bytes(data)
        if backup:
            (work / "candidate.ctxp.old").write_bytes(fixture)
        result = run(command(executable, base, "-e"), work)
        assert result.returncode == 0 and rejection in result.stdout, result.stdout
        assert ("Resuming from a checkpoint." in result.stdout) == backup, result.stdout
        verdict(work, base, "prime" if base == PRIME else "composite")
        print(f"PASS deterministic checkpoint {label}", flush=True)


def with_checksum(data):
    checksum = (~zlib.crc32(data) ^ 0xA23777AC) & 0xFFFFFFFF
    return data + checksum.to_bytes(4, sys.byteorder)


def ordinary_checkpoint_candidate(executable, root):
    work = root / "ordinary-checkpoint"
    work.mkdir()
    fixture = checkpoint_fixture(executable, work, "-q")
    assert struct.unpack_from("=i", fixture) == (3,)
    assert struct.unpack_from("=II", fixture, 20) == (COMPOSITE, 12)
    legacy = with_checksum(struct.pack("=i", 1) + fixture[4:20] + fixture[28:-4])
    for label, base, data, resume in (
        ("same-base", COMPOSITE, fixture, True),
        ("wrong-base", PRIME, fixture, False),
        ("wrong-size", COMPOSITE, with_checksum(fixture[:24] + struct.pack("=I", 13) + fixture[28:-4]), False),
        ("legacy", COMPOSITE, legacy, True),
    ):
        work = root / f"ordinary-{label}"
        work.mkdir()
        (work / "candidate.ctx").write_bytes(data)
        if label == "wrong-base":
            (work / "candidate.ctx.old").write_bytes(legacy)
        result = run(command(executable, base, "-q"), work)
        assert result.returncode == 0, result.stdout
        assert ("Resuming from a checkpoint." in result.stdout) == resume, result.stdout
        assert ("invalid context" in result.stdout) != resume, result.stdout
        verdict(work, base, "a probable prime" if base == PRIME else "composite")
        print(f"PASS ordinary checkpoint {label}", flush=True)


def checkpoint_paths(executable, root):
    for mode, name in (("-q", "candidate.ctx"), ("-e", "candidate.ctxp")):
        work = root / f"checkpoint-paths{mode}"
        work.mkdir()
        for suffix in ("", ".old", ".new"):
            (work / (name + suffix)).write_text(f"<soft_link>stored{suffix}</soft_link>\n")
        (work / "stored").write_bytes(b"old checkpoint")
        checkpoint_fixture(executable, work, mode, context="stored")
        assert (work / "stored.old").read_bytes() == b"old checkpoint"
        assert not (work / "stored.new").exists()
        result = run(command(executable, COMPOSITE, mode), work)
        assert result.returncode == 0 and "Resuming from a checkpoint." in result.stdout, result.stdout
        assert not (work / "stored").exists() and not (work / "stored.old").exists()
        assert (work / name).read_text() == "<soft_link>stored</soft_link>\n"
    print("PASS checkpoint rotation and cleanup resolve soft links", flush=True)


def proof_verdict_mismatch(executable, root):
    work = root / "proof-verdict-mismatch"
    work.mkdir()
    results = work / "results.txt"
    results.mkdir()
    args = command(executable, COMPOSITE, "-p") + ["--proof-storage=disk"]
    original = run(args, work)
    assert "Cannot write 'results.txt' file" in original.stdout, original.stdout
    results.rmdir()

    # A completed context retains the original verdict. Change one digit in
    # the saved proof residue while keeping both the composite flag and CRC valid.
    point = work / "candidate_0.ckpt"
    original_digits = point.read_bytes()[:-4]
    byte_in_digit = 0 if sys.byteorder == "little" else 3
    for field, offset in (("res64", 8), ("old64", len(original_digits) - 4)):
        digits = bytearray(original_digits)
        digits[offset + byte_in_digit] ^= 1
        point.write_bytes(with_checksum(digits))
        result = run(args, work)
        assert result.returncode == 1 and "Reported verdict or residue disagrees" in result.stdout, result.stdout
        assert not results.exists()
        print(f"PASS proof rejects a changed composite {field}", flush=True)


def certificate_checkpoint(executable, root):
    work = root / "certificate-context"
    work.mkdir()
    proof = run(command(executable, COMPOSITE, "-p"), work)
    assert proof.returncode == 0, proof.stdout
    cert = work / "candidate.cert"

    def generate():
        result = run(command(executable, COMPOSITE, "-s"), work)
        assert result.returncode == 0, result.stdout
        return cert.read_bytes(), re.search(r"ckey = ([0-9A-F]+)", result.stdout)[1]

    first, first_key = generate()
    fixture = checkpoint_fixture(executable, work, "-c")
    assert struct.unpack_from("=i", fixture) == (4,)
    assert struct.unpack_from("=I", fixture, 28) == (zlib.crc32(first),)
    second, second_key = generate()
    if second == first:
        time.sleep(1.1)
        second, second_key = generate()
    assert second != first and second_key != first_key
    legacy = with_checksum(struct.pack("=i", 3) + fixture[4:28] + fixture[32:-4])
    for label, checkpoint, certificate, key, resumes in (
        ("same", fixture, first, first_key, True),
        ("different", fixture, second, second_key, False),
        ("legacy", legacy, first, first_key, True),
    ):
        trial = work / label
        trial.mkdir()
        (trial / "candidate.ctx").write_bytes(checkpoint)
        (trial / "candidate.cert").write_bytes(certificate)
        result = run(command(executable, COMPOSITE, "-c"), trial)
        assert result.returncode == 0 and f"is checked, ckey = {key}" in result.stdout, result.stdout
        assert ("Resuming from a checkpoint." in result.stdout) == resumes, result.stdout
    print("PASS certificate context identity, replacement and legacy resume", flush=True)


def failed_validation(executable, root):
    work = root / "failed-validation"
    work.mkdir()
    results = work / "results.txt"
    results.mkdir()
    args = command(executable, COMPOSITE, "-q") + ["-x", "i32"]
    original = run(args, work)
    assert "Cannot write 'results.txt' file" in original.stdout, original.stdout
    results.rmdir()
    checkpoint = work / "candidate.ctx"
    saved = checkpoint.read_bytes()
    assert struct.unpack_from("=i", saved, 8) == (-1,)
    # Resume a finished test with an unmistakable saved elapsed time.
    timed = saved[:12] + struct.pack("=d", 125.0) + saved[20:-4]
    checkpoint.write_bytes(with_checksum(timed))
    resumed = run(args, work)
    assert resumed.returncode == 0 and "time = 00:02:05" in resumed.stdout, resumed.stdout
    (work / "results.txt").unlink()
    print("PASS finished checkpoint retains elapsed test time", flush=True)
    # Replace the saved Gerbicz–Li accumulator with the final PRP residue.
    registers = saved[32:-4]
    assert len(registers) % 2 == 0
    final = registers[:len(registers) // 2]
    checkpoint.write_bytes(with_checksum(saved[:32] + final + final))
    result = run(args, work)
    assert result.returncode == 1 and "validation failed!" in result.stdout, result.stdout
    assert " is composite" not in result.stdout
    print("PASS failed Gerbicz–Li validation returns failure", flush=True)


def proof_validation_retry(executable, root):
    work = root / "proof-validation-retry"
    work.mkdir()
    results = work / "results.txt"
    results.mkdir()
    args = command(executable, PRIME, "-p") + ["-x", "i32"]
    first = run(args + ["--proof-storage=disk"], work)
    assert "Cannot write 'results.txt' file" in first.stdout, first.stdout
    results.rmdir()
    proof = (work / "candidate.proof").read_bytes()
    checkpoint = work / "candidate.ctx"
    original = checkpoint.read_bytes()
    assert struct.unpack_from("=i", original, 8) == (-1,)
    registers = original[32:-4]
    assert len(registers) % 2 == 0
    # The context CRC stays valid, but the check accumulator is wrong.
    residue = registers[:len(registers) // 2]
    damaged = with_checksum(original[:32] + residue + residue)
    points = list(work.glob("*.ckpt"))
    assert points

    for label, switches in (("disk", ["--proof-storage=disk"]), ("ram", [])):
        trial = work / label
        trial.mkdir()
        for point in points:
            shutil.copyfile(point, trial / point.name)
        for name in ("candidate.ctx", "candidate.ctx.old"):
            (trial / name).write_bytes(damaged)

        result = run(args + switches, trial)
        assert result.returncode == 1 and "validation failed!" in result.stdout, result.stdout
        if label == "ram":
            assert "Proof checkpoints: RAM (" in result.stdout, result.stdout
        assert "Resuming from a checkpoint." in result.stdout, result.stdout
        assert not list(trial.glob("candidate.ctx*"))
        assert not (trial / "results.txt").exists()

        retry = run(args + switches, trial)
        assert retry.returncode == 0 and "Resuming from a checkpoint." not in retry.stdout, retry.stdout
        verdict(trial, PRIME, "a probable prime")
        assert (trial / "candidate.proof").read_bytes() == proof
        print(f"PASS {label} proof retries cleanly after validation failure", flush=True)


def witness_recheck(executable, root):
    work = root / "witness-recheck"
    work.mkdir()
    fixture = checkpoint_fixture(executable, work, base=PRIME)
    flags = struct.unpack_from("=i", fixture, 40)[0]
    digits = 44 + 4 * flags
    assert len(fixture) - digits - 4 == 4096 * 4
    # An incorrect squaring may leave a stable but wrong residue. Resume from
    # such a residue so both reads agree while the independent run disagrees.
    (work / "candidate.ctxp").write_bytes(with_checksum(fixture[:digits] + bytes(4096 * 4)))
    result = run(command(executable, PRIME, "-e"), work)
    assert result.returncode == 1 and "Independent witness recomputation disagrees" in result.stdout, result.stdout
    assert " is composite" not in result.stdout and " is prime" not in result.stdout
    reports = work / "results.txt"
    assert not reports.exists() or " is " not in reports.read_text()
    print("PASS independent arithmetic rejects a wrong prime witness", flush=True)


def hardware_check_failure(executable, root):
    work = root / "hardware-check-failure"
    work.mkdir()
    # The standard x64 CPU build starts -h at GFN-16, base 550,000,000.
    checkpoint = checkpoint_fixture(executable, work, "-q", base=550_000_000,
                                    options=("-n", "16", "-x", "i32"))
    # Mark an incomplete state as finished, so benchmark validation fails.
    data = checkpoint[:8] + struct.pack("=i", -1) + checkpoint[12:-4]
    (work / "candidate.ctx").write_bytes(with_checksum(data))
    result = run([str(executable), "-h", "-x", "i32", "-f", "candidate"], work)
    assert result.returncode == 1 and "test failed!" in result.stdout, result.stdout
    print("PASS hardware check returns failure on an invalid result", flush=True)


def default_proof_names(executable, cyclo, root):
    work = root / "default-proof-names"
    work.mkdir()
    options = ["-n", "12", "-b", str(COMPOSITE)]
    for engine in (executable, cyclo):
        result = run([str(engine), "-p", *options], work)
        assert result.returncode == 0, result.stdout
    gfn = work / f"g12_{COMPOSITE}.proof"
    assert gfn.exists() and (work / f"cyclo12_{COMPOSITE}.proof").exists()
    before = gfn.read_bytes()
    for engine, prefix in ((executable, "g"), (cyclo, "cyclo")):
        result = run([str(engine), "-s", *options], work)
        assert result.returncode == 0 and "ckey = " in result.stdout, result.stdout
        assert (work / f"{prefix}12_{COMPOSITE}.cert").is_file()
    assert gfn.read_bytes() == before
    print("PASS GFN and cyclo use distinct default proof and certificate names", flush=True)


def failure_cases(executable, cyclo, root):
    work = root / "cyclo"
    work.mkdir()
    for args, message in (
        (["-e"], "-e is not supported by cyclo"),
        (["-q", "-x", "i32"], "-x i32 is not supported by cyclo"),
        (["-q", "-xi32"], "-x i32 is not supported by cyclo"),
    ):
        result = run([str(cyclo), *args, "-n", "12", "-b", str(PRIME)], work)
        assert result.returncode != 0 and message in result.stdout, result.stdout
        assert not list(work.iterdir())
    print("PASS cyclo rejects unsupported options", flush=True)

    for mode in ("-q", "-e"):
        work = root / f"checkpoint-open-failure{mode}"
        work.mkdir()
        checkpoint = "candidate.ctx" if mode == "-q" else "candidate.ctxp"
        (work / (checkpoint + ".new")).mkdir()
        if mode == "-q":
            result = run(command(executable, COMPOSITE, mode), work)
            assert result.returncode == 1 and "cannot open file" in result.stdout, result.stdout
        else:
            checkpoint_fixture(executable, work, mode, failure=True)
        assert not (work / checkpoint).exists() and not (work / "results.txt").exists()
        print(f"PASS checkpoint open failure {mode}", flush=True)

    work = root / "result-write-failure"
    work.mkdir()
    contents = b"x" * (1024 * 1024)
    path = work / "results.txt"
    path.write_bytes(contents)

    def limit_file_size():
        signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
        resource.setrlimit(resource.RLIMIT_FSIZE, (len(contents), len(contents)))

    result = run(command(executable, COMPOSITE, "-p"), work, preexec_fn=limit_file_size)
    assert result.returncode != 0 and "Cannot write 'results.txt' file" in result.stdout, result.stdout
    assert path.read_bytes() == contents
    print("PASS failed result write returns failure", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("genefer", "cyclo", "oracle"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="gfn-regressions-") as directory:
        root = Path(directory)
        known_answers(args.genefer.resolve(), args.oracle.resolve(), root)
        numeric_options(args.genefer.resolve(), root)
        checkpoint_recovery(args.genefer.resolve(), root)
        ordinary_checkpoint_candidate(args.genefer.resolve(), root)
        checkpoint_paths(args.genefer.resolve(), root)
        proof_verdict_mismatch(args.genefer.resolve(), root)
        certificate_checkpoint(args.genefer.resolve(), root)
        failed_validation(args.genefer.resolve(), root)
        proof_validation_retry(args.genefer.resolve(), root)
        witness_recheck(args.genefer.resolve(), root)
        hardware_check_failure(args.genefer.resolve(), root)
        default_proof_names(args.genefer.resolve(), args.cyclo.resolve(), root)
        failure_cases(args.genefer.resolve(), args.cyclo.resolve(), root)


if __name__ == "__main__":
    main()
