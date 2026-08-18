# Quantum Benchmarker & Error Mitigation Engine (`quantum-benchmarker`)

A modular, fully tested Python framework to benchmark quantum circuit fidelity under realistic hardware noise profiles (Superconducting Qubits vs. Trapped Ions) and apply Zero-Noise Extrapolation (ZNE) with Richardson polynomial curve fitting for quantum error mitigation.

---

## 📌 Project Overview & Motivation

Noisy Intermediate-Scale Quantum (NISQ) devices suffer from physical environmental noise, state decay, cross-talk, and measurement readout errors. To quantify and mitigate these impairments without fault-tolerant quantum error correction codes (which require thousands of physical qubits per logical qubit), software-based **Quantum Error Mitigation (QEM)** techniques like **Zero-Noise Extrapolation (ZNE)** are crucial.

This project:
1. Simulates realistic hardware modalities (**Superconducting Transmon Qubits** vs. **Trapped Ion Qubits**) using Qiskit Aer noise models.
2. Evaluates multi-qubit entanglement circuit fidelity ($n=4$ qubit **GHZ state** state preparation).
3. Sweeps noise scaling factors ($1.0\times, 1.5\times, 2.0\times$).
4. Applies **Richardson ZNE polynomial extrapolation** to estimate the zero-noise limit ($0.0\times$).

---

## 🔬 Physics & Theory

### 1. Quantum Noise Channels

#### Depolarizing Channel
A depolarizing channel models uniform loss of quantum information. For a $d$-dimensional Hilbert space (where $d = 2^k$ for a $k$-qubit gate), the channel $\mathcal{E}_{\text{depol}}$ acts on density matrix $\rho$ as:
$$\mathcal{E}_{\text{depol}}(\rho) = (1 - p)\rho + p \frac{I}{d}$$

- **1-Qubit Depolarizing Error**: Applied after standard 1-qubit single gates (`u1`, `u2`, `u3`, `rx`, `ry`, `rz`, `h`).
- **2-Qubit Depolarizing Error**: Models entangling gate infidelity and capacitive/motional cross-talk during `cx` and `cz` operations.

#### Readout Error
Measurement readout errors occur during qubit state discrimination. A classical assignment error matrix $M$ distorts the measurement probability vector:
$$M = \begin{pmatrix} 1 - p_{\text{readout}} & p_{\text{readout}} \\ p_{\text{readout}} & 1 - p_{\text{readout}} \end{pmatrix}$$

### 2. Hardware Modality Comparison

| Hardware Modality | 1-Qubit Depolarizing Error | 2-Qubit Depolarizing Error | Readout Error | Typical Physical Characteristics |
| :--- | :--- | :--- | :--- | :--- |
| **Superconducting Qubits** | $0.0010$ ($10^{-3}$) | $0.0150$ ($1.5 \times 10^{-2}$) | $0.0300$ ($3\%$) | Fast gate times ($\sim 10\text{ns}$), higher cross-talk, shorter coherence time ($T_1, T_2$). |
| **Trapped Ions** | $0.0003$ ($3 \times 10^{-4}$) | $0.0040$ ($4 \times 10^{-3}$) | $0.0050$ ($0.5\%$) | All-to-all connectivity, long coherence times, high-fidelity gates, slower gate speeds. |

---

## 🧮 Zero-Noise Extrapolation (ZNE) Theory

Zero-Noise Extrapolation artificially amplifies hardware noise by scaling noise parameters by factors $\lambda \in \{1.0, 1.5, 2.0, \dots\}$.

1. Let $E(\lambda)$ denote the expectation value or fidelity measured at noise scale $\lambda$.
2. We sample $E(\lambda_1), E(\lambda_2), \dots, E(\lambda_m)$ where $\lambda_1 = 1.0$.
3. We fit a Richardson polynomial $P(\lambda)$ through the data points:
   $$P(\lambda) = \sum_{k=0}^{n} a_k \lambda^k$$
4. Evaluating $P(0)$ yields the zero-noise mitigated expectation value $E(0)$.

---

## ⚡ Quantum Circuit Diagrams

### 4-Qubit GHZ Entanglement Circuit
![4-Qubit GHZ Circuit](ghz_circuit.png)

### 2-Qubit Grover's Search Circuit
![2-Qubit Grover Circuit](grover_circuit.png)

---

## 📁 Repository Structure

```text
quantum-benchmarker/
│
├── config.py                 # Noise presets for Superconducting & Trapped Ion modalities
├── simulator.py              # Qiskit Aer NoiseModel builder & Richardson ZNE fitting math
├── benchmark.py              # GHZ and Grover circuit generators & benchmark sweep engine
├── main.py                   # CLI driver, formatted ASCII tables, and Matplotlib chart saver
├── ghz_circuit.png           # 4-Qubit GHZ state preparation diagram
├── grover_circuit.png        # 2-Qubit Grover search diagram
├── benchmark_results.png     # Unmitigated vs ZNE Mitigated fidelity double-bar chart
├── requirements.txt          # Pinned dependency specification
├── tests/
│   └── test_benchmarker.py   # Unit test suite verifying circuits, noise channels, and ZNE math
└── README.md                 # Project documentation
```

---

## 🚀 Installation & Running

### 1. Prerequisites & Installation

Ensure Python 3.10+ is installed. Clone the repository and install dependencies:

```bash
pip install -r requirements.txt
```

### 2. Run the Benchmark

Execute `main.py` to run benchmark sweeps across both hardware profiles, print formatted console output, and output `benchmark_results.png`:

```bash
python main.py
```

### 3. Run Unit Tests

Execute `pytest` to run all unit tests:

```bash
pytest tests/test_benchmarker.py -v
```

---

## 📊 Sample Output

```text
==============================================================================
                    QUANTUM BENCHMARK & ERROR MITIGATION (ZNE) RESULTS
==============================================================================
+--------------------------+----------+--------------+-------------------+--------+
| Hardware Modality        | Ideal    | Unmitigated  | Mitigated (ZNE)   | Gain   |
+--------------------------+----------+--------------+-------------------+--------+
| Superconducting Qubits   | 1.0000   | 0.8255       | 0.9245            | +0.0990|
| Trapped Ions             | 1.0000   | 0.9520       | 0.9880            | +0.0360|
+--------------------------+----------+--------------+-------------------+--------+
==============================================================================

[+] Benchmark comparison plot saved successfully to: /path/to/benchmark_results.png
```

---

## 📜 License
MIT License.
