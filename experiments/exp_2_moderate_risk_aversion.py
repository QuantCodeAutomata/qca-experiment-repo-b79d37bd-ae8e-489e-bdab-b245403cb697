"""Experiment 2: Moderate Risk Aversion (γ=0.1).

Test inventory-based market making strategy against symmetric benchmark with
moderate risk aversion parameter γ=0.1, showing clear variance reduction benefits.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.simulation import SimulationParams, MarketMakingSimulator
from src.visualization import plot_pnl_histogram, plot_inventory_histogram, create_summary_table


def run_experiment() -> None:
    """Run Experiment 2: Moderate Risk Aversion (γ=0.1)."""
    
    # Initialize simulation parameters
    params = SimulationParams(
        T=1.0,
        sigma=2.0,
        dt=0.005,
        k=1.5,
        A=140.0,
        gamma=0.1,
        S0=100.0,
        q0=0,
        X0=0.0,
        n_paths=1000,
        random_seed=42
    )
    
    print("=" * 70)
    print("Experiment 2: Moderate Risk Aversion (γ=0.1)")
    print("=" * 70)
    print("\nSimulation Parameters:")
    print(f"  Time horizon (T):     {params.T}")
    print(f"  Volatility (σ):       {params.sigma}")
    print(f"  Time step (dt):       {params.dt}")
    print(f"  Decay parameter (k):  {params.k}")
    print(f"  Intensity base (A):   {params.A}")
    print(f"  Risk aversion (γ):    {params.gamma}")
    print(f"  Initial price (S₀):   {params.S0}")
    print(f"  Number of paths:      {params.n_paths}")
    
    # Compute and display theoretical spread
    simulator = MarketMakingSimulator(params)
    theoretical_spread = simulator.compute_spread(0.0)
    print(f"\nTheoretical spread at t=0: {theoretical_spread:.4f}")
    print("  (Expected value from paper: ~1.29)")
    
    # Run Monte Carlo simulation
    print("\nRunning Monte Carlo simulation...")
    results = simulator.run_monte_carlo()
    
    # Display results
    summary_table = create_summary_table(results, params.gamma)
    print(summary_table)
    
    # Save results to file
    results_dir = Path(__file__).parent.parent / "results" / "exp_2"
    results_dir.mkdir(parents=True, exist_ok=True)
    
    with open(results_dir / "summary.txt", "w") as f:
        f.write(summary_table)
    
    # Generate plots
    print("Generating plots...")
    plot_pnl_histogram(results, params.gamma, results_dir / "pnl_histogram.png")
    plot_inventory_histogram(results, params.gamma, results_dir / "inventory_histogram.png")
    
    print(f"\nResults saved to: {results_dir}")
    print("  - summary.txt")
    print("  - pnl_histogram.png")
    print("  - inventory_histogram.png")
    
    print("\n" + "=" * 70)
    print("Expected Results from Paper (Table 1):")
    print("=" * 70)
    print("Inventory Strategy:")
    print("  Mean P&L:       ~62.94")
    print("  Std P&L:        ~5.89")
    print("  Mean Inventory: ~0.10")
    print("  Std Inventory:  ~2.80")
    print("\nSymmetric Strategy:")
    print("  Mean P&L:       ~67.21")
    print("  Std P&L:        ~13.43")
    print("  Mean Inventory: ~-0.018")
    print("  Std Inventory:  ~8.66")
    print("=" * 70)


if __name__ == "__main__":
    run_experiment()
