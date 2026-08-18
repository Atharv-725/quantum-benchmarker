"""Hardware noise and architecture configuration presets for Quantum Benchmarker.

Defines noise parameters for Superconducting Qubits and Trapped Ion architectures.
"""

from typing import Dict, Any

SUPERCONDUCTING_CONFIG: Dict[str, Any] = {
    "name": "Superconducting Qubits",
    "single_qubit_depolarizing": 0.001,
    "two_qubit_depolarizing": 0.015,
    "readout_error": 0.03,
}

TRAPPED_ION_CONFIG: Dict[str, Any] = {
    "name": "Trapped Ions",
    "single_qubit_depolarizing": 0.0003,
    "two_qubit_depolarizing": 0.004,
    "readout_error": 0.005,
}
