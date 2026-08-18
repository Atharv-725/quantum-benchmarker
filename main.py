"""CLI Driver for Quantum Benchmarker.

Executes GHZ state benchmark sweeps across Superconducting Qubit and Trapped Ion hardware modalities,
applies Zero-Noise Extrapolation (ZNE) error mitigation, prints formatted tabular results,
and generates benchmark_results.png comparative fidelity chart.
"""

import os
from typing import Dict, Any, List
import matplotlib.pyplot as plt
import numpy as np

from config import SUPERCONDUCTING_CONFIG, TRAPPED_ION_CONFIG
from benchmark import run_hardware_benchmark


def print_tabular_results(results: List[Dict[str, Any]]) -> None:
    """Print clean, formatted ASCII tabular benchmark results to stdout.

    Args:
        results: List of benchmark result dictionaries from run_hardware_benchmark.
    """
    print("\n" + "=" * 78)
    print(f"{'QUANTUM BENCHMARK & ERROR MITIGATION (ZNE) RESULTS':^78}")
    print("=" * 78)

    header = f"| {'Hardware Modality':<24} | {'Ideal':<8} | {'Unmitigated':<12} | {'Mitigated (ZNE)':<15} | {'Gain':<6} |"
    divider = "+" + "-" * 26 + "+" + "-" * 10 + "+" + "-" * 14 + "+" + "-" * 17 + "+" + "-" * 8 + "+"

    print(divider)
    print(header)
    print(divider)

    for r in results:
        name = r["name"]
        ideal = f"{r['ideal_fidelity']:.4f}"
        unmit = f"{r['unmitigated_fidelity']:.4f}"
        mit = f"{r['mitigated_fidelity']:.4f}"
        gain_val = r['mitigated_fidelity'] - r['unmitigated_fidelity']
        gain = f"+{gain_val:.4f}" if gain_val >= 0 else f"{gain_val:.4f}"

        print(f"| {name:<24} | {ideal:<8} | {unmit:<12} | {mit:<15} | {gain:<6} |")

    print(divider)
    print("=" * 78 + "\n")


def generate_benchmark_plot(results: List[Dict[str, Any]], output_path: str = "benchmark_results.png") -> None:
    """Generate and save a double-bar plot comparing Unmitigated vs Mitigated fidelity.

    Args:
        results: Benchmark results list.
        output_path: File path to save the generated plot image.
    """
    plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
    
    fig, ax = plt.subplots(figsize=(10, 6), dpi=300)

    modalities = [r["name"] for r in results]
    unmitigated_scores = [r["unmitigated_fidelity"] for r in results]
    mitigated_scores = [r["mitigated_fidelity"] for r in results]

    x = np.arange(len(modalities))
    width = 0.35

    rects1 = ax.bar(x - width / 2, unmitigated_scores, width, label="Unmitigated (Noise Scale = 1.0)", color="#e74c3c", alpha=0.85)
    rects2 = ax.bar(x + width / 2, mitigated_scores, width, label="Mitigated (Richardson ZNE)", color="#2ecc71", alpha=0.85)

    # Ideal baseline horizontal line
    ax.axhline(y=1.0, color="#2c3e50", linestyle="--", linewidth=1.5, label="Ideal Noiseless Baseline (F = 1.0)")

    # Chart details
    ax.set_ylabel("Circuit Fidelity (State Overlap)", fontsize=12, fontweight="bold")
    ax.set_title("Quantum Circuit Fidelity Benchmark: Unmitigated vs. ZNE Mitigated", fontsize=14, fontweight="bold", pad=15)
    ax.set_xticks(x)
    ax.set_xticklabels(modalities, fontsize=11, fontweight="bold")
    ax.set_ylim(0.0, 1.15)
    ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="none", fontsize=10)
    ax.grid(axis="y", linestyle=":", alpha=0.6)

    # Bar value labels
    def add_labels(rects):
        for rect in rects:
            height = rect.get_height()
            ax.annotate(
                f"{height:.3f}",
                xy=(rect.get_x() + rect.get_width() / 2, height),
                xytext=(0, 4),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=10,
                fontweight="bold",
            )

    add_labels(rects1)
    add_labels(rects2)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()
    print(f"[+] Benchmark comparison plot saved successfully to: {os.path.abspath(output_path)}")


def main() -> None:
    """Execute the full quantum benchmarking pipeline across hardware modalities."""
    print("[*] Initializing Quantum Circuit Fidelity Benchmark...")

    # Hardware configurations to benchmark
    configs = [SUPERCONDUCTING_CONFIG, TRAPPED_ION_CONFIG]
    results = []

    for cfg in configs:
        print(f"[*] Running benchmark for {cfg['name']} profile...")
        res = run_hardware_benchmark(hw_config=cfg, n_qubits=4, shots=2000, scale_factors=[1.0, 1.5, 2.0])
        results.append(res)

    # Print tabular summary
    print_tabular_results(results)

    # Generate comparative double-bar plot
    generate_benchmark_plot(results, output_path="benchmark_results.png")


if __name__ == "__main__":
    main()
