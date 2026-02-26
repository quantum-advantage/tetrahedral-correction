"""
Tetrahedral Correction — Zero-overhead quantum error suppression.

A geometry-derived transpiler pass that improves multi-qubit gate fidelity
by inserting RZ rotations based on the tetrahedral deficit angle. Works with
both Qiskit and Amazon Braket circuits.

Hardware-validated on IBM Quantum (ibm_fez, ibm_torino):
  4q: +0.9%  |  8q: +3.1%  |  12q: +7.9%  |  16q: +10.5%  |  20q: +16.9%

Published: DOI 10.5281/zenodo.18450507
Author: Devin Phillip Davis / Agile Defense Systems (CAGE 9HUP5)
Framework: DNA::}{::lang v51.843
"""

__version__ = "1.0.0"
__author__ = "Devin Phillip Davis"

from tetrahedral_correction.constants import (
    THETA_LOCK_DEG,
    THETA_TETRA_HALF_DEG,
    DELTA_DEG,
    DELTA_RAD,
    CHI_PC,
)
from tetrahedral_correction.braket_pass import (
    apply_tetrahedral_correction_braket,
    build_ghz_corrected_braket,
    ghz_fidelity,
)

__all__ = [
    "THETA_LOCK_DEG",
    "THETA_TETRA_HALF_DEG",
    "DELTA_DEG",
    "DELTA_RAD",
    "CHI_PC",
    "apply_tetrahedral_correction_braket",
    "build_ghz_corrected_braket",
    "ghz_fidelity",
]

# Qiskit pass available if qiskit is installed
try:
    from tetrahedral_correction.qiskit_pass import (
        TetrahedralCorrectionPass,
        apply_tetrahedral_correction,
        build_ghz_corrected,
    )
    __all__ += [
        "TetrahedralCorrectionPass",
        "apply_tetrahedral_correction",
        "build_ghz_corrected",
    ]
except ImportError:
    pass
