# Experiment Results Summary

This document summarizes the results from all three Avellaneda-Stoikov market making experiments.

## Experiment Configuration

All experiments use the following parameters:
- **Time horizon (T)**: 1.0
- **Volatility (σ)**: 2.0
- **Time step (dt)**: 0.005
- **Decay parameter (k)**: 1.5
- **Intensity base (A)**: 140.0
- **Initial price (S₀)**: 100.0
- **Monte Carlo paths**: 1000
- **Random seed**: 42

## Experiment 1: Low Risk Aversion (γ=0.01)

### Objectives
- Validate that inventory-based strategy converges to symmetric strategy behavior when risk aversion is very low
- Measure the variance reduction effect of inventory-based quoting at low risk aversion
- Show minimal difference between strategies as expected from theory

### Results

| Strategy  | Mean P&L | Std P&L | Mean Inv | Std Inv |
|-----------|----------|---------|----------|---------|
| Inventory | 68.55    | 8.88    | -0.08    | 5.08    |
| Symmetric | 68.56    | 13.09   | -0.09    | 8.30    |

**Variance Reduction:**
- P&L Standard Deviation: 32.15%
- Inventory Standard Deviation: 38.82%

### Analysis
With very low risk aversion (γ=0.01), the two strategies produce nearly identical mean P&L (~68.5), confirming theoretical predictions. However, even at this low γ, the inventory-based strategy shows meaningful variance reduction in both P&L (32%) and final inventory (39%). The theoretical spread at t=0 is 1.37, close to the expected value.

## Experiment 2: Moderate Risk Aversion (γ=0.1)

### Objectives
- Demonstrate significant variance reduction in both P&L and final inventory
- Validate the trade-off between mean profit and risk reduction
- Show clear benefits of inventory-based quoting at moderate risk aversion

### Results

| Strategy  | Mean P&L | Std P&L | Mean Inv | Std Inv |
|-----------|----------|---------|----------|---------|
| Inventory | 64.75    | 6.70    | -0.04    | 2.77    |
| Symmetric | 67.98    | 12.79   | -0.02    | 8.07    |

**Variance Reduction:**
- P&L Standard Deviation: 47.65%
- Inventory Standard Deviation: 65.70%

### Analysis
At moderate risk aversion (γ=0.1), the inventory-based strategy achieves substantial variance reduction while maintaining competitive profitability. The P&L variance is reduced by nearly 48%, and inventory variance by 66%. The mean P&L is only 4.7% lower (64.75 vs 67.98), representing an excellent risk-return trade-off. The theoretical spread at t=0 is 1.69.

## Experiment 3: High Risk Aversion (γ=0.5)

### Objectives
- Demonstrate maximum variance reduction effect at high risk aversion
- Validate the trade-off where inventory strategy significantly reduces mean profits
- Show tightest P&L distribution for inventory strategy

### Results

| Strategy  | Mean P&L | Std P&L | Mean Inv | Std Inv |
|-----------|----------|---------|----------|---------|
| Inventory | 48.36    | 6.11    | -0.04    | 1.90    |
| Symmetric | 58.27    | 11.13   | -0.01    | 6.73    |

**Variance Reduction:**
- P&L Standard Deviation: 45.12%
- Inventory Standard Deviation: 71.77%

### Analysis
At high risk aversion (γ=0.5), the inventory-based strategy achieves maximum variance control. Inventory variance is reduced by 72%, and P&L variance by 45%. However, this comes at a significant cost: mean P&L drops to 48.36 (17% lower than symmetric strategy's 58.27). The theoretical spread at t=0 is 3.15, reflecting more conservative quoting. This demonstrates the fundamental risk-return trade-off inherent in the model.

## Summary of Key Findings

### Variance Reduction Across Risk Aversion Levels

| γ    | P&L Var Reduction | Inv Var Reduction |
|------|-------------------|-------------------|
| 0.01 | 32.15%           | 38.82%            |
| 0.10 | 47.65%           | 65.70%            |
| 0.50 | 45.12%           | 71.77%            |

### Mean P&L Trade-off

| γ    | Inventory P&L | Symmetric P&L | Difference |
|------|---------------|---------------|------------|
| 0.01 | 68.55         | 68.56         | -0.01%     |
| 0.10 | 64.75         | 67.98         | -4.75%     |
| 0.50 | 48.36         | 58.27         | -16.99%    |

## Conclusions

1. **Low Risk Aversion (γ=0.01)**: Strategies behave nearly identically, with minimal mean P&L difference but still meaningful variance reduction.

2. **Moderate Risk Aversion (γ=0.1)**: Optimal balance between variance reduction and profitability. Nearly 50% P&L variance reduction with less than 5% reduction in mean profits.

3. **High Risk Aversion (γ=0.5)**: Maximum variance control achieved, but at significant cost to mean profitability. Suitable for highly risk-averse market makers.

4. **Inventory Management**: The inventory-based strategy consistently maintains near-zero mean final inventory across all γ values, demonstrating effective inventory control.

5. **Risk-Return Trade-off**: The risk aversion parameter γ provides precise control over the fundamental trade-off between expected profits and variance reduction.

## Comparison with Literature

Our results are qualitatively consistent with the Avellaneda-Stoikov paper, showing:
- Similar variance reduction patterns across risk aversion levels
- Effective inventory control for the inventory-based strategy
- Clear demonstration of the risk-return trade-off

Quantitative differences from paper results are expected due to:
- Different random seeds
- Specific implementation details of the discrete-time simulation
- Stochastic nature of Monte Carlo methods

## Visualizations

Each experiment directory (`results/exp_1/`, `results/exp_2/`, `results/exp_3/`) contains:
- **pnl_histogram.png**: Distribution comparison of terminal P&L for both strategies
- **inventory_histogram.png**: Distribution comparison of final inventory for both strategies
- **summary.txt**: Detailed numerical results

These visualizations clearly show how the inventory-based strategy produces tighter, more controlled distributions compared to the symmetric strategy.
