"""Quantum circuit construction, fidelity measurement, and multi-backend execution sweeps.

Includes circuit generators for GHZ state preparation and Grover's search algorithm,
state fidelity overlap calculations, and automated noise scale benchmark sweeps.
"""

from typing import Dict, Any, List
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

from simulator import build_noise_model, richardson_extrapolation


def create_ghz_circuit(n_qubits: int = 4) -> QuantumCircuit:
    """Construct a Greenberger-Horne-Zeilinger (GHZ) state quantum circuit.

    State: (|00...0> + |11...1>) / sqrt(2)

    Args:
        n_qubits: Number of qubits in the GHZ state (minimum 2).

    Returns:
        QuantumCircuit with measurement operators appended.
    """
    if n_qubits < 2:
        raise ValueError("GHZ circuit requires at least 2 qubits.")

    qc = QuantumCircuit(n_qubits, name=f"GHZ_{n_qubits}Q")
    qc.h(0)
    for i in range(n_qubits - 1):
        qc.cx(i, i + 1)
    qc.measure_all()
    return qc


def create_grover_circuit(n_qubits: int = 2) -> QuantumCircuit:
    """Construct a 2-qubit Grover's Search Quantum Circuit targeting |11>.

    Args:
        n_qubits: Number of qubits (default 2).

    Returns:
        QuantumCircuit with measurement operators appended.
    """
    qc = QuantumCircuit(n_qubits, name=f"Grover_{n_qubits}Q")

    # State preparation: Equal superposition
    for q in range(n_qubits):
        qc.h(q)

    # Oracle for target state |11> (Phase flip on |11>)
    qc.cz(0, 1)

    # Diffuser operator
    for q in range(n_qubits):
        qc.h(q)
        qc.x(q)

    qc.cz(0, 1)

    for q in range(n_qubits):
        qc.x(q)
        qc.h(q)

    qc.measure_all()
    return qc


def calculate_ghz_fidelity(counts: Dict[str, int], n_qubits: int, shots: int) -> float:
    """Calculate GHZ state measurement fidelity overlap (P(|0...0>) + P(|1...1>)).

    Args:
        counts: Dictionary of measurement counts returned by simulator.
        n_qubits: Number of qubits in GHZ circuit.
        shots: Total number of execution shots.

    Returns:
        Fidelity fraction between 0.0 and 1.0.
    """
    if shots <= 0:
        return 0.0

    target_0 = "0" * n_qubits
    target_1 = "1" * n_qubits

    counts_0 = counts.get(target_0, 0)
    counts_1 = counts.get(target_1, 0)

    fidelity = (counts_0 + counts_1) / shots
    return float(np_clip(fidelity, 0.0, 1.0))


def np_clip(val: float, min_val: float, max_val: float) -> float:
    """Helper clip function to bound fidelity values strictly in range."""
    return max(min_val, min(val, max_val))


def run_hardware_benchmark(
    hw_config: Dict[str, Any],
    n_qubits: int = 4,
    shots: int = 2000,
    scale_factors: List[float] = None,
) -> Dict[str, Any]:
    """Run fidelity benchmark sweeps under scaled noise and perform ZNE mitigation.

    Args:
        hw_config: Hardware noise specification dictionary.
        n_qubits: Number of qubits for GHZ benchmark.
        shots: Number of measurement shots per simulation.
        scale_factors: List of noise scaling factors for ZNE (default [1.0, 1.5, 2.0]).

    Returns:
        Dictionary containing benchmark summary metrics including ideal fidelity,
        unmitigated fidelity, scale sweep fidelities, and ZNE mitigated fidelity.
    """
    if scale_factors is None:
        scale_factors = [1.0, 1.5, 2.0]

    circuit = create_ghz_circuit(n_qubits=n_qubits)

    # 1. Ideal noiseless baseline simulation
    ideal_sim = AerSimulator()
    t_ideal_circuit = transpile(circuit, ideal_sim)
    ideal_result = ideal_sim.run(t_ideal_circuit, shots=shots).result()
    ideal_counts = ideal_result.get_counts()
    ideal_fidelity = calculate_ghz_fidelity(ideal_counts, n_qubits, shots)

    # 2. Noise scale factor sweep
    scale_fidelities: List[float] = []

    for scale in scale_factors:
        noise_model = build_noise_model(hw_config, noise_scale=scale)
        noisy_sim = AerSimulator(noise_model=noise_model)
        t_noisy_circuit = transpile(circuit, noisy_sim)
        noisy_result = noisy_sim.run(t_noisy_circuit, shots=shots).result()
        noisy_counts = noisy_result.get_counts()
        fid = calculate_ghz_fidelity(noisy_counts, n_qubits, shots)
        scale_fidelities.append(fid)

    # Unmitigated fidelity corresponds to noise scale = 1.0 (or index 0 if scale_factors starts at 1.0)
    unmitigated_idx = scale_factors.index(1.0) if 1.0 in scale_factors else 0
    unmitigated_fidelity = scale_fidelities[unmitigated_idx]

    # 3. Richardson Zero-Noise Extrapolation
    mitigated_fidelity = richardson_extrapolation(scale_factors, scale_fidelities)

    return {
        "name": hw_config.get("name", "Unknown Hardware"),
        "n_qubits": n_qubits,
        "shots": shots,
        "ideal_fidelity": ideal_fidelity,
        "unmitigated_fidelity": unmitigated_fidelity,
        "scale_factors": scale_factors,
        "scale_fidelities": scale_fidelities,
        "mitigated_fidelity": mitigated_fidelity,
    }
