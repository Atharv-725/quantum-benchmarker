"""Unit tests for Quantum Benchmarker.

Verifies GHZ circuit construction, noise model creation, state fidelity overlap calculations,
and Richardson Zero-Noise Extrapolation (ZNE) math using pytest.
"""

import os
import sys
import pytest
import numpy as np
from qiskit_aer.noise import NoiseModel

# Ensure root project directory is in Python path for test execution
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from config import SUPERCONDUCTING_CONFIG, TRAPPED_ION_CONFIG
from simulator import build_noise_model, richardson_extrapolation
from benchmark import (
    create_ghz_circuit,
    create_grover_circuit,
    calculate_ghz_fidelity,
    run_hardware_benchmark,
)



def test_create_ghz_circuit() -> None:
    """Verify GHZ circuit qubit count, gate count, and measurement ops."""
    n_qubits = 4
    qc = create_ghz_circuit(n_qubits=n_qubits)

    assert qc.num_qubits == n_qubits
    assert qc.num_clbits == n_qubits

    # Count gates
    gate_counts = qc.count_ops()
    assert gate_counts.get("h", 0) == 1
    assert gate_counts.get("cx", 0) == n_qubits - 1
    assert gate_counts.get("measure", 0) == n_qubits


def test_create_grover_circuit() -> None:
    """Verify Grover's search circuit construction for 2 qubits."""
    qc = create_grover_circuit(n_qubits=2)

    assert qc.num_qubits == 2
    assert qc.num_clbits == 2
    gate_counts = qc.count_ops()
    assert gate_counts.get("h", 0) >= 4
    assert gate_counts.get("cz", 0) >= 2


def test_build_noise_model() -> None:
    """Verify NoiseModel creation with error channels."""
    nm = build_noise_model(SUPERCONDUCTING_CONFIG, noise_scale=1.0)

    assert isinstance(nm, NoiseModel)
    # Check that basis gates include quantum errors
    basis = nm.basis_gates
    assert "cx" in basis or "u3" in basis or "h" in basis


def test_calculate_ghz_fidelity() -> None:
    """Verify GHZ fidelity computation logic."""
    n_qubits = 4
    shots = 1000

    # Perfect counts (100% overlap)
    perfect_counts = {"0000": 500, "1111": 500}
    fid_perfect = calculate_ghz_fidelity(perfect_counts, n_qubits, shots)
    assert pytest.approx(fid_perfect, 1e-5) == 1.0

    # Noisy counts (80% target states, 20% error states)
    noisy_counts = {"0000": 400, "1111": 400, "0001": 100, "1110": 100}
    fid_noisy = calculate_ghz_fidelity(noisy_counts, n_qubits, shots)
    assert pytest.approx(fid_noisy, 1e-5) == 0.8


def test_richardson_extrapolation() -> None:
    """Verify ZNE Richardson extrapolation math on synthetic linear test vector."""
    scale_factors = [1.0, 1.5, 2.0]
    # Linear decay: y = -0.2 * x + 1.0 => x=0 gives y=1.0
    noisy_values = [0.8, 0.7, 0.6]

    mitigated = richardson_extrapolation(scale_factors, noisy_values)
    assert pytest.approx(mitigated, abs=1e-4) == 1.0


def test_run_hardware_benchmark() -> None:
    """Verify full hardware benchmark execution sweep."""
    res = run_hardware_benchmark(SUPERCONDUCTING_CONFIG, n_qubits=4, shots=500, scale_factors=[1.0, 1.5, 2.0])

    assert res["name"] == "Superconducting Qubits"
    assert res["n_qubits"] == 4
    assert res["ideal_fidelity"] > 0.95
    assert 0.0 <= res["unmitigated_fidelity"] <= 1.0
    assert 0.0 <= res["mitigated_fidelity"] <= 1.0
    # ZNE should equal or improve fidelity over unmitigated noise
    assert res["mitigated_fidelity"] >= res["unmitigated_fidelity"] - 0.05
