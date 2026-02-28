"""Core simulation engine for Avellaneda-Stoikov market making strategies."""

import numpy as np
from typing import Tuple, Dict, Any
from dataclasses import dataclass


@dataclass
class SimulationParams:
    """Parameters for the market making simulation."""
    T: float  # Time horizon
    sigma: float  # Volatility
    dt: float  # Time step
    k: float  # Order arrival intensity decay parameter
    A: float  # Order arrival intensity base parameter
    gamma: float  # Risk aversion parameter
    S0: float  # Initial mid-price
    q0: int  # Initial inventory
    X0: float  # Initial cash position
    n_paths: int  # Number of Monte Carlo paths
    random_seed: int = 42  # Random seed for reproducibility


class MarketMakingSimulator:
    """Simulator for Avellaneda-Stoikov market making strategies."""
    
    def __init__(self, params: SimulationParams):
        """Initialize simulator with given parameters.
        
        Args:
            params: Simulation parameters
        """
        self.params = params
        self.n_steps = int(params.T / params.dt)
        
    def compute_spread(self, t: float) -> float:
        """Compute optimal bid-ask spread.
        
        Args:
            t: Current time
            
        Returns:
            Optimal spread
        """
        p = self.params
        time_to_maturity = p.T - t
        spread = (p.gamma * p.sigma**2 * time_to_maturity + 
                 2 * np.log(1 + p.gamma / p.k) / p.gamma)
        return spread
    
    def compute_reservation_price(self, S: float, q: int, t: float) -> float:
        """Compute reservation price for inventory strategy.
        
        Args:
            S: Current mid-price
            q: Current inventory
            t: Current time
            
        Returns:
            Reservation price
        """
        p = self.params
        time_to_maturity = p.T - t
        r = S - q * p.gamma * p.sigma**2 * time_to_maturity
        return r
    
    def compute_fill_probability(self, delta: float) -> float:
        """Compute fill probability for a quote at distance delta from mid.
        
        Args:
            delta: Distance from mid-price
            
        Returns:
            Fill probability for this time step (lambda * dt)
        """
        p = self.params
        intensity = p.A * np.exp(-p.k * delta)
        prob = min(intensity * p.dt, 1.0)  # Cap at 1.0
        return prob
    
    def simulate_path_inventory_strategy(
        self, 
        rng: np.random.Generator
    ) -> Tuple[float, int]:
        """Simulate one path using inventory-based strategy.
        
        Args:
            rng: Random number generator
            
        Returns:
            Tuple of (terminal P&L, final inventory)
        """
        p = self.params
        
        # Initialize state
        S = p.S0
        q = p.q0
        X = p.X0
        
        # Simulate path
        for step in range(self.n_steps):
            t = step * p.dt
            
            # Compute reservation price and spread
            r = self.compute_reservation_price(S, q, t)
            spread = self.compute_spread(t)
            
            # Compute bid and ask quotes centered around reservation price
            bid = r - spread / 2
            ask = r + spread / 2
            
            # Compute distances from mid-price
            delta_bid = S - bid
            delta_ask = ask - S
            
            # Compute fill probabilities
            prob_bid = self.compute_fill_probability(delta_bid)
            prob_ask = self.compute_fill_probability(delta_ask)
            
            # Simulate executions (Bernoulli trials)
            bid_filled = rng.random() < prob_bid
            ask_filled = rng.random() < prob_ask
            
            if bid_filled:
                # Buy at bid price
                X -= bid
                q += 1
                
            if ask_filled:
                # Sell at ask price
                X += ask
                q -= 1
            
            # Update mid-price: ±σ√dt with equal probability
            price_change = p.sigma * np.sqrt(p.dt)
            if rng.random() < 0.5:
                S += price_change
            else:
                S -= price_change
        
        # Compute terminal P&L
        terminal_pnl = X + q * S
        
        return terminal_pnl, q
    
    def simulate_path_symmetric_strategy(
        self,
        rng: np.random.Generator
    ) -> Tuple[float, int]:
        """Simulate one path using symmetric strategy.
        
        Args:
            rng: Random number generator
            
        Returns:
            Tuple of (terminal P&L, final inventory)
        """
        p = self.params
        
        # Initialize state
        S = p.S0
        q = p.q0
        X = p.X0
        
        # Simulate path
        for step in range(self.n_steps):
            t = step * p.dt
            
            # Compute spread (same as inventory strategy)
            spread = self.compute_spread(t)
            
            # Compute bid and ask quotes centered around mid-price S
            bid = S - spread / 2
            ask = S + spread / 2
            
            # Compute distances from mid-price
            delta_bid = S - bid
            delta_ask = ask - S
            
            # Compute fill probabilities
            prob_bid = self.compute_fill_probability(delta_bid)
            prob_ask = self.compute_fill_probability(delta_ask)
            
            # Simulate executions (Bernoulli trials)
            bid_filled = rng.random() < prob_bid
            ask_filled = rng.random() < prob_ask
            
            if bid_filled:
                # Buy at bid price
                X -= bid
                q += 1
                
            if ask_filled:
                # Sell at ask price
                X += ask
                q -= 1
            
            # Update mid-price: ±σ√dt with equal probability
            price_change = p.sigma * np.sqrt(p.dt)
            if rng.random() < 0.5:
                S += price_change
            else:
                S -= price_change
        
        # Compute terminal P&L
        terminal_pnl = X + q * S
        
        return terminal_pnl, q
    
    def run_monte_carlo(self) -> Dict[str, Dict[str, Any]]:
        """Run Monte Carlo simulation for both strategies.
        
        Returns:
            Dictionary with results for both strategies
        """
        p = self.params
        
        # Initialize storage for results
        inventory_pnls = np.zeros(p.n_paths)
        inventory_final_q = np.zeros(p.n_paths)
        symmetric_pnls = np.zeros(p.n_paths)
        symmetric_final_q = np.zeros(p.n_paths)
        
        # Run simulations
        for path_idx in range(p.n_paths):
            # Use same seed for both strategies to ensure fair comparison
            seed = p.random_seed + path_idx
            
            # Inventory strategy
            rng_inv = np.random.default_rng(seed)
            pnl_inv, q_inv = self.simulate_path_inventory_strategy(rng_inv)
            inventory_pnls[path_idx] = pnl_inv
            inventory_final_q[path_idx] = q_inv
            
            # Symmetric strategy (same random seed)
            rng_sym = np.random.default_rng(seed)
            pnl_sym, q_sym = self.simulate_path_symmetric_strategy(rng_sym)
            symmetric_pnls[path_idx] = pnl_sym
            symmetric_final_q[path_idx] = q_sym
        
        # Compute statistics
        results = {
            'inventory': {
                'pnl_mean': np.mean(inventory_pnls),
                'pnl_std': np.std(inventory_pnls, ddof=1),
                'final_q_mean': np.mean(inventory_final_q),
                'final_q_std': np.std(inventory_final_q, ddof=1),
                'pnl_all': inventory_pnls,
                'final_q_all': inventory_final_q
            },
            'symmetric': {
                'pnl_mean': np.mean(symmetric_pnls),
                'pnl_std': np.std(symmetric_pnls, ddof=1),
                'final_q_mean': np.mean(symmetric_final_q),
                'final_q_std': np.std(symmetric_final_q, ddof=1),
                'pnl_all': symmetric_pnls,
                'final_q_all': symmetric_final_q
            }
        }
        
        return results
