"""Visualization utilities for market making simulation results."""

import numpy as np
import matplotlib.pyplot as plt
from typing import Dict, Any
from pathlib import Path


def plot_pnl_histogram(
    results: Dict[str, Dict[str, Any]],
    gamma: float,
    output_path: Path
) -> None:
    """Plot P&L distribution histogram for both strategies.
    
    Args:
        results: Dictionary containing results for both strategies
        gamma: Risk aversion parameter
        output_path: Path to save the plot
    """
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Extract P&L data
    inv_pnl = results['inventory']['pnl_all']
    sym_pnl = results['symmetric']['pnl_all']
    
    # Determine bin edges
    all_pnl = np.concatenate([inv_pnl, sym_pnl])
    bins = np.linspace(all_pnl.min(), all_pnl.max(), 30)
    
    # Plot histograms
    ax.hist(sym_pnl, bins=bins, alpha=0.6, label='Symmetric', color='blue', edgecolor='black')
    ax.hist(inv_pnl, bins=bins, alpha=0.6, label='Inventory', color='red', edgecolor='black')
    
    # Add vertical lines for means
    ax.axvline(results['symmetric']['pnl_mean'], color='blue', linestyle='--', 
               linewidth=2, label=f"Symmetric mean: {results['symmetric']['pnl_mean']:.2f}")
    ax.axvline(results['inventory']['pnl_mean'], color='red', linestyle='--',
               linewidth=2, label=f"Inventory mean: {results['inventory']['pnl_mean']:.2f}")
    
    ax.set_xlabel('Terminal P&L', fontsize=12)
    ax.set_ylabel('Frequency', fontsize=12)
    ax.set_title(f'P&L Distribution Comparison (γ={gamma})', fontsize=14)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()


def plot_inventory_histogram(
    results: Dict[str, Dict[str, Any]],
    gamma: float,
    output_path: Path
) -> None:
    """Plot final inventory distribution histogram for both strategies.
    
    Args:
        results: Dictionary containing results for both strategies
        gamma: Risk aversion parameter
        output_path: Path to save the plot
    """
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Extract inventory data
    inv_q = results['inventory']['final_q_all']
    sym_q = results['symmetric']['final_q_all']
    
    # Determine bin edges
    all_q = np.concatenate([inv_q, sym_q])
    bins = np.linspace(all_q.min(), all_q.max(), 30)
    
    # Plot histograms
    ax.hist(sym_q, bins=bins, alpha=0.6, label='Symmetric', color='blue', edgecolor='black')
    ax.hist(inv_q, bins=bins, alpha=0.6, label='Inventory', color='red', edgecolor='black')
    
    # Add vertical lines for means
    ax.axvline(results['symmetric']['final_q_mean'], color='blue', linestyle='--',
               linewidth=2, label=f"Symmetric mean: {results['symmetric']['final_q_mean']:.2f}")
    ax.axvline(results['inventory']['final_q_mean'], color='red', linestyle='--',
               linewidth=2, label=f"Inventory mean: {results['inventory']['final_q_mean']:.2f}")
    
    ax.set_xlabel('Final Inventory', fontsize=12)
    ax.set_ylabel('Frequency', fontsize=12)
    ax.set_title(f'Final Inventory Distribution Comparison (γ={gamma})', fontsize=14)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()


def create_summary_table(results: Dict[str, Dict[str, Any]], gamma: float) -> str:
    """Create a formatted summary table of results.
    
    Args:
        results: Dictionary containing results for both strategies
        gamma: Risk aversion parameter
        
    Returns:
        Formatted string table
    """
    table = f"\n{'='*70}\n"
    table += f"Avellaneda-Stoikov Market Making Results (γ={gamma})\n"
    table += f"{'='*70}\n\n"
    
    table += f"{'Strategy':<15} {'Mean P&L':<15} {'Std P&L':<15} {'Mean Inv':<15} {'Std Inv':<15}\n"
    table += f"{'-'*70}\n"
    
    # Inventory strategy
    table += f"{'Inventory':<15} "
    table += f"{results['inventory']['pnl_mean']:>14.2f} "
    table += f"{results['inventory']['pnl_std']:>14.2f} "
    table += f"{results['inventory']['final_q_mean']:>14.2f} "
    table += f"{results['inventory']['final_q_std']:>14.2f}\n"
    
    # Symmetric strategy
    table += f"{'Symmetric':<15} "
    table += f"{results['symmetric']['pnl_mean']:>14.2f} "
    table += f"{results['symmetric']['pnl_std']:>14.2f} "
    table += f"{results['symmetric']['final_q_mean']:>14.2f} "
    table += f"{results['symmetric']['final_q_std']:>14.2f}\n"
    
    table += f"{'-'*70}\n"
    
    # Calculate variance reduction
    pnl_var_reduction = (1 - (results['inventory']['pnl_std'] / results['symmetric']['pnl_std'])) * 100
    inv_var_reduction = (1 - (results['inventory']['final_q_std'] / results['symmetric']['final_q_std'])) * 100
    
    table += f"\nVariance Reduction:\n"
    table += f"  P&L Std:       {pnl_var_reduction:>6.2f}%\n"
    table += f"  Inventory Std: {inv_var_reduction:>6.2f}%\n"
    
    table += f"{'='*70}\n"
    
    return table
