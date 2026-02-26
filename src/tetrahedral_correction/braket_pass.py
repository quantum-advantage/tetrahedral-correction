"""Amazon Braket implementation of tetrahedral deficit correction.

Applies RZ(+δ) on target and RZ(-δ·χ_PC) on control after each CNot gate.
No AWS credentials required — works with LocalSimulator.
"""

from __future__ import annotations

from braket.circuits import Circuit, Instruction
from braket.circuits import gates as braket_gates

from tetrahedral_correction.constants import DELTA_RAD, CHI_PC


def apply_tetrahedral_correction_braket(
    circuit: Circuit,
    delta: float = DELTA_RAD,
    chi_pc: float = CHI_PC,
) -> Circuit:
    """Apply tetrahedral deficit correction to a Braket circuit.

    After each CNot gate, inserts:
      - RZ(+delta) on target qubit
      - RZ(-delta * chi_pc) on control qubit

    Args:
        circuit: Input Braket Circuit.
        delta: Correction angle in radians (default: 0.050493 rad = 2.893°).
        chi_pc: Phase conjugation quality (default: 0.946).

    Returns:
        New corrected Circuit.
    """
    corrected = Circuit()
    corrections = 0

    for instruction in circuit.instructions:
        corrected.add_instruction(instruction)

        if isinstance(instruction.operator, braket_gates.CNot):
            targets = list(instruction.target)
            control = targets[0]
            target = targets[1]
            corrected.add_instruction(Instruction(braket_gates.Rz(delta), target))
            corrected.add_instruction(Instruction(braket_gates.Rz(-delta * chi_pc), control))
            corrections += 1

    return corrected


def build_ghz_corrected_braket(
    n_qubits: int,
    corrected: bool = True,
    delta: float = DELTA_RAD,
    chi_pc: float = CHI_PC,
) -> Circuit:
    """Build a GHZ state circuit with optional tetrahedral correction.

    Args:
        n_qubits: Number of qubits (>= 2).
        corrected: Whether to apply tetrahedral correction.
        delta: Correction angle in radians.
        chi_pc: Phase conjugation quality.

    Returns:
        Braket Circuit preparing |GHZ_n⟩ = (|0...0⟩ + |1...1⟩)/√2.
    """
    if n_qubits < 2:
        raise ValueError("GHZ requires at least 2 qubits")

    qc = Circuit()
    qc.h(0)
    for i in range(n_qubits - 1):
        qc.cnot(i, i + 1)

    if corrected:
        qc = apply_tetrahedral_correction_braket(qc, delta, chi_pc)

    return qc


def ghz_fidelity(counts: dict, n_qubits: int) -> float:
    """Estimate GHZ state fidelity from measurement counts.

    F_GHZ = (P(|0...0⟩) + P(|1...1⟩)) / 2
    Genuine entanglement threshold: F > 0.5

    Args:
        counts: Measurement outcome counts (e.g., {"00": 500, "11": 480, ...}).
        n_qubits: Number of qubits.

    Returns:
        Estimated fidelity in [0, 1].
    """
    total = sum(counts.values())
    if total == 0:
        return 0.0

    zero_state = "0" * n_qubits
    one_state = "1" * n_qubits

    p_zero = counts.get(zero_state, 0) / total
    p_one = counts.get(one_state, 0) / total

    return (p_zero + p_one)


def run_benchmark(
    qubit_sizes: list[int] | None = None,
    shots: int = 10000,
) -> dict:
    """Run GHZ fidelity benchmark on Braket LocalSimulator.

    Compares standard vs tetrahedral-corrected circuits.
    No AWS credentials required.

    Args:
        qubit_sizes: List of qubit counts to test (default: [4, 8, 12, 16, 20]).
        shots: Number of measurement shots per circuit.

    Returns:
        Dict with benchmark results including fidelity comparisons.
    """
    from braket.devices import LocalSimulator

    if qubit_sizes is None:
        qubit_sizes = [4, 8, 12, 16, 20]

    device = LocalSimulator()
    results = []

    for n in qubit_sizes:
        # Standard GHZ
        std_circuit = build_ghz_corrected_braket(n, corrected=False)
        std_circuit_m = Circuit().add_circuit(std_circuit)
        for q in range(n):
            std_circuit_m.measure(q)
        std_result = device.run(std_circuit_m, shots=shots).result()
        std_counts = dict(std_result.measurement_counts)
        f_std = ghz_fidelity(std_counts, n)

        # Corrected GHZ
        cor_circuit = build_ghz_corrected_braket(n, corrected=True)
        cor_circuit_m = Circuit().add_circuit(cor_circuit)
        for q in range(n):
            cor_circuit_m.measure(q)
        cor_result = device.run(cor_circuit_m, shots=shots).result()
        cor_counts = dict(cor_result.measurement_counts)
        f_cor = ghz_fidelity(cor_counts, n)

        results.append({
            "n_qubits": n,
            "fidelity_standard": round(f_std, 6),
            "fidelity_corrected": round(f_cor, 6),
            "genuine_entanglement_std": f_std > 0.5,
            "genuine_entanglement_cor": f_cor > 0.5,
        })

    return {
        "benchmark": "GHZ Tetrahedral Correction",
        "simulator": "braket_local_sv",
        "shots": shots,
        "delta_rad": DELTA_RAD,
        "chi_pc": CHI_PC,
        "results": results,
    }
