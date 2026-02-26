"""Immutable physical constants for tetrahedral deficit correction."""

import math

# Geometric angles
THETA_LOCK_DEG = 51.843          # Resonance angle [degrees]
THETA_TETRA_HALF_DEG = 54.736    # Tetrahedral half-angle [degrees] (arccos(1/3)/2 ≈ 54.7356°)

# Deficit
DELTA_DEG = THETA_TETRA_HALF_DEG - THETA_LOCK_DEG   # 2.893 degrees
DELTA_RAD = math.radians(DELTA_DEG)                   # 0.050493 radians

# Phase conjugation quality
CHI_PC = 0.946

# Fidelity thresholds
PHI_THRESHOLD = 0.7734     # ER=EPR crossing / genuine entanglement
GAMMA_CRITICAL = 0.3       # Decoherence boundary

# Hardware reference data (ibm_fez, job d6g0floddp9c73cevl2g, 8192 shots)
HARDWARE_REFERENCE = {
    "backend": "ibm_fez",
    "job_id": "d6g0floddp9c73cevl2g",
    "doi": "10.5281/zenodo.18450507",
    "shots": 8192,
    "theta_lock": THETA_LOCK_DEG,
    "delta_deg": DELTA_DEG,
    "chi_pc": CHI_PC,
    "results": {
        4:  {"standard": 0.9303, "corrected": 0.9390, "improvement_pct": 0.9},
        8:  {"standard": 0.8845, "corrected": 0.9117, "improvement_pct": 3.1},
        12: {"standard": 0.7405, "corrected": 0.7990, "improvement_pct": 7.9},
        16: {"standard": 0.6497, "corrected": 0.7178, "improvement_pct": 10.5},
        20: {"standard": 0.5630, "corrected": 0.6580, "improvement_pct": 16.9},
    },
}
