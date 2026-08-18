"""Qiskit Aer noise model generation and Zero-Noise Extrapolation (ZNE) math.

Provides functions to construct realistic hardware noise models and perform
Richardson polynomial extrapolation for error mitigation.
"""

from typing import List, Dict, Any
import numpy as np
from qiskit_aer.noise import NoiseModel, depolarizing_error, ReadoutError


def build_noise_model(config: Dict[str, Any], noise_scale: float = 1.0) -> NoiseModel:
    """Construct a Qiskit Aer NoiseModel with scaled noise parameters.

    Args:
        config: Hardware configuration dictionary containing noise error rates.
            Expected keys: 'single_qubit_depolarizing', 'two_qubit_depolarizing', 'readout_error'.
        noise_scale: Scaling factor for noise parameters (e.g. 1.0, 1.5, 2.0).

    Returns:
        NoiseModel configured with depolarizing and readout errors.
    """
    noise_model = NoiseModel()

    # Scale 1-qubit depolarizing error rate
    p1_raw = config.get("single_qubit_depolarizing", 0.001) * noise_scale
    p1 = min(max(p1_raw, 0.0), 0.75)  # Physical limit for 1-qubit depolarizing channel is 4/3 * (1-p)

    if p1 > 0:
        err1 = depolarizing_error(p1, 1)
        single_qubit_gates = ["u1", "u2", "u3", "rx", "ry", "rz", "h"]
        noise_model.add_all_qubit_quantum_error(err1, single_qubit_gates)

    # Scale 2-qubit depolarizing error rate
    p2_raw = config.get("two_qubit_depolarizing", 0.015) * noise_scale
    p2 = min(max(p2_raw, 0.0), 0.9375)  # Physical limit for 2-qubit depolarizing channel is 16/15 * (1-p)

    if p2 > 0:
        err2 = depolarizing_error(p2, 2)
        two_qubit_gates = ["cx", "cz"]
        noise_model.add_all_qubit_quantum_error(err2, two_qubit_gates)

    # Scale Readout Error
    pro_raw = config.get("readout_error", 0.03) * noise_scale
    pro = min(max(pro_raw, 0.0), 0.4999)  # Readout error probability capped below 0.5

    if pro > 0:
        probabilities = [[1.0 - pro, pro], [pro, 1.0 - pro]]
        readout_err = ReadoutError(probabilities)
        noise_model.add_all_qubit_readout_error(readout_err)

    return noise_model


def richardson_extrapolation(scale_factors: List[float], noisy_values: List[float]) -> float:
    """Perform Richardson extrapolation to estimate the zero-noise value (scale = 0.0).

    Fits a polynomial through (scale_factor, noisy_value) pairs and evaluates
    the fitted curve at scale_factor = 0.0.

    Args:
        scale_factors: List of noise scaling factors (e.g., [1.0, 1.5, 2.0]).
        noisy_values: Observed fidelity or metric values corresponding to scale factors.

    Returns:
        Extrapolated fidelity bounded in range [0.0, 1.0].

    Raises:
        ValueError: If inputs are empty or lengths do not match.
    """
    if not scale_factors or not noisy_values:
        raise ValueError("scale_factors and noisy_values must not be empty.")
    if len(scale_factors) != len(noisy_values):
        raise ValueError("scale_factors and noisy_values must have the same length.")

    x = np.array(scale_factors, dtype=float)
    y = np.array(noisy_values, dtype=float)

    if len(x) == 1:
        extrapolated = float(y[0])
    else:
        degree = min(1, len(x) - 1)  # Linear extrapolation for stability
        poly = np.polyfit(x, y, deg=degree)
        extrapolated = float(np.polyval(poly, 0.0))

    # Bound fidelity within physical range [0.0, 1.0]
    return float(np.clip(extrapolated, 0.0, 1.0))
