"""Tests for tetrahedral correction — Braket and constants."""

import math
import pytest
from tetrahedral_correction.constants import (
    THETA_LOCK_DEG, THETA_TETRA_HALF_DEG, DELTA_DEG, DELTA_RAD,
    CHI_PC, HARDWARE_REFERENCE,
)
from tetrahedral_correction.braket_pass import (
    apply_tetrahedral_correction_braket,
    build_ghz_corrected_braket,
    ghz_fidelity,
    run_benchmark,
)
from braket.circuits import Circuit


class TestConstants:
    def test_theta_lock(self):
        assert THETA_LOCK_DEG == 51.843

    def test_theta_tetra_half(self):
        assert THETA_TETRA_HALF_DEG == 54.736

    def test_delta_positive(self):
        assert DELTA_DEG > 0

    def test_delta_value(self):
        assert abs(DELTA_DEG - 2.893) < 0.001

    def test_delta_rad_consistency(self):
        assert abs(DELTA_RAD - math.radians(DELTA_DEG)) < 1e-10

    def test_chi_pc(self):
        assert CHI_PC == 0.946

    def test_hardware_reference_backend(self):
        assert HARDWARE_REFERENCE["backend"] == "ibm_fez"

    def test_hardware_reference_job(self):
        assert HARDWARE_REFERENCE["job_id"] == "d6g0floddp9c73cevl2g"

    def test_hardware_20q_improvement(self):
        assert HARDWARE_REFERENCE["results"][20]["improvement_pct"] == 16.9


class TestBraketCorrection:
    def test_empty_circuit_unchanged(self):
        qc = Circuit().h(0)
        corrected = apply_tetrahedral_correction_braket(qc)
        assert len(corrected.instructions) == 1

    def test_cnot_gets_two_rz(self):
        qc = Circuit().h(0).cnot(0, 1)
        corrected = apply_tetrahedral_correction_braket(qc)
        # H + CNot + RZ(target) + RZ(control) = 4
        assert len(corrected.instructions) == 4

    def test_three_cnots_get_six_rz(self):
        qc = Circuit().h(0).cnot(0, 1).cnot(1, 2).cnot(2, 3)
        corrected = apply_tetrahedral_correction_braket(qc)
        # H + 3*(CNot + 2*RZ) = 1 + 9 = 10
        assert len(corrected.instructions) == 10

    def test_custom_delta(self):
        qc = Circuit().cnot(0, 1)
        corrected = apply_tetrahedral_correction_braket(qc, delta=0.1, chi_pc=1.0)
        assert len(corrected.instructions) == 3

    def test_no_cnot_no_change(self):
        qc = Circuit().h(0).h(1).h(2)
        corrected = apply_tetrahedral_correction_braket(qc)
        assert len(corrected.instructions) == 3


class TestGHZBuilder:
    def test_ghz_2(self):
        qc = build_ghz_corrected_braket(2, corrected=False)
        assert len(qc.instructions) == 2  # H + CNot

    def test_ghz_corrected(self):
        qc = build_ghz_corrected_braket(4, corrected=True)
        # H + 3*(CNot + 2*RZ) = 1 + 9 = 10
        assert len(qc.instructions) == 10

    def test_ghz_uncorrected(self):
        qc = build_ghz_corrected_braket(4, corrected=False)
        assert len(qc.instructions) == 4  # H + 3*CNot

    def test_ghz_min_qubits(self):
        with pytest.raises(ValueError):
            build_ghz_corrected_braket(1)


class TestFidelity:
    def test_perfect_ghz(self):
        counts = {"0000": 5000, "1111": 5000}
        assert ghz_fidelity(counts, 4) == 1.0

    def test_zero_state_only(self):
        counts = {"0000": 10000}
        assert ghz_fidelity(counts, 4) == 1.0

    def test_uniform_random(self):
        counts = {format(i, '04b'): 625 for i in range(16)}
        f = ghz_fidelity(counts, 4)
        assert abs(f - 0.125) < 0.001

    def test_empty_counts(self):
        assert ghz_fidelity({}, 4) == 0.0

    def test_genuine_threshold(self):
        counts = {"0000": 3000, "1111": 2500, "0101": 4500}
        f = ghz_fidelity(counts, 4)
        assert f > 0.5  # genuine entanglement


class TestBenchmark:
    def test_benchmark_runs(self):
        results = run_benchmark(qubit_sizes=[2, 4], shots=100)
        assert len(results["results"]) == 2
        assert results["simulator"] == "braket_local_sv"

    def test_benchmark_keys(self):
        results = run_benchmark(qubit_sizes=[2], shots=100)
        r = results["results"][0]
        assert "fidelity_standard" in r
        assert "fidelity_corrected" in r
        assert "genuine_entanglement_std" in r

    def test_simulator_perfect_fidelity(self):
        """On a perfect simulator, both should be ~1.0."""
        results = run_benchmark(qubit_sizes=[4], shots=10000)
        r = results["results"][0]
        assert r["fidelity_standard"] > 0.99
        assert r["fidelity_corrected"] > 0.99
