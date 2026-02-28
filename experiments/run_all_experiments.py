"""Run all three Avellaneda-Stoikov market making experiments."""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from experiments.exp_1_low_risk_aversion import run_experiment as run_exp_1
from experiments.exp_2_moderate_risk_aversion import run_experiment as run_exp_2
from experiments.exp_3_high_risk_aversion import run_experiment as run_exp_3


def main() -> None:
    """Run all experiments sequentially."""
    print("\n" + "=" * 70)
    print("AVELLANEDA-STOIKOV MARKET MAKING EXPERIMENTS")
    print("=" * 70)
    print("\nRunning all three experiments...")
    print("This may take a few minutes...\n")
    
    # Run Experiment 1: Low Risk Aversion (γ=0.01)
    run_exp_1()
    print("\n")
    
    # Run Experiment 2: Moderate Risk Aversion (γ=0.1)
    run_exp_2()
    print("\n")
    
    # Run Experiment 3: High Risk Aversion (γ=0.5)
    run_exp_3()
    print("\n")
    
    print("=" * 70)
    print("ALL EXPERIMENTS COMPLETED")
    print("=" * 70)
    print("\nResults saved to:")
    results_dir = Path(__file__).parent.parent / "results"
    print(f"  {results_dir / 'exp_1'}")
    print(f"  {results_dir / 'exp_2'}")
    print(f"  {results_dir / 'exp_3'}")
    print("\n")


if __name__ == "__main__":
    main()
