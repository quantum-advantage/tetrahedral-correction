"""Example: Run tetrahedral correction benchmark on Amazon Braket LocalSimulator.

No AWS credentials required. Demonstrates the correction on a perfect simulator.
On real hardware, the improvement is +0.9% to +16.9% (see HARDWARE_REFERENCE).

Usage:
    python examples/braket_benchmark.py
"""

import json
from tetrahedral_correction.braket_pass import run_benchmark
from tetrahedral_correction.constants import HARDWARE_REFERENCE


def main():
    print("=" * 70)
    print("Tetrahedral Deficit Correction — Braket LocalSimulator Benchmark")
    print("=" * 70)
    print()

    # Run on local simulator
    print("Running GHZ benchmark on LocalSimulator (no AWS credentials needed)...")
    results = run_benchmark(qubit_sizes=[4, 8, 12, 16, 20], shots=10000)

    print(f"\nSimulator: {results['simulator']}")
    print(f"Shots: {results['shots']}")
    print(f"δ = {results['delta_rad']:.6f} rad (2.893°)")
    print(f"χ_PC = {results['chi_pc']}")
    print()

    print("Simulator Results (ideal — both should be ~1.0):")
    print("-" * 55)
    print(f"{'Qubits':>6} | {'F_standard':>10} | {'F_corrected':>11} | {'Genuine':>7}")
    print("-" * 55)
    for r in results["results"]:
        print(f"{r['n_qubits']:6d} | {r['fidelity_standard']:10.4f} | "
              f"{r['fidelity_corrected']:11.4f} | {'✓' if r['genuine_entanglement_cor'] else '✗':>7}")

    print()
    print("=" * 70)
    print("Hardware Reference (ibm_fez, job d6g0floddp9c73cevl2g)")
    print("=" * 70)
    print()
    print("On real noisy hardware, the correction produces SCALING improvement:")
    print("-" * 65)
    print(f"{'Qubits':>6} | {'F_standard':>10} | {'F_corrected':>11} | {'Improvement':>11}")
    print("-" * 65)
    for n, data in sorted(HARDWARE_REFERENCE["results"].items()):
        print(f"{n:6d} | {data['standard']:10.4f} | {data['corrected']:11.4f} | "
              f"+{data['improvement_pct']:>9.1f}%")

    print()
    print(f"DOI: {HARDWARE_REFERENCE['doi']}")
    print(f"Job ID: {HARDWARE_REFERENCE['job_id']} (independently verifiable)")
    print()
    print("The correction is a single geometric constant (δ = 2.893°) that")
    print("works across architectures. On a perfect simulator it has no effect;")
    print("on real hardware it compensates for systematic phase drift.")

    # Save results
    with open("braket_benchmark_results.json", "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to braket_benchmark_results.json")


if __name__ == "__main__":
    main()
