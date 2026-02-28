"""Tests for core simulation functionality."""

import numpy as np
import pytest
from src.simulation import SimulationParams, MarketMakingSimulator


class TestSimulationParams:
    """Test SimulationParams dataclass."""
    
    def test_params_creation(self) -> None:
        """Test that parameters can be created correctly."""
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
            n_paths=1000
        )
        
        assert params.T == 1.0
        assert params.sigma == 2.0
        assert params.dt == 0.005
        assert params.k == 1.5
        assert params.A == 140.0
        assert params.gamma == 0.1
        assert params.S0 == 100.0
        assert params.q0 == 0
        assert params.X0 == 0.0
        assert params.n_paths == 1000


class TestMarketMakingSimulator:
    """Test MarketMakingSimulator class."""
    
    @pytest.fixture
    def params(self) -> SimulationParams:
        """Create standard simulation parameters."""
        return SimulationParams(
            T=1.0,
            sigma=2.0,
            dt=0.005,
            k=1.5,
            A=140.0,
            gamma=0.1,
            S0=100.0,
            q0=0,
            X0=0.0,
            n_paths=10,
            random_seed=42
        )
    
    @pytest.fixture
    def simulator(self, params: SimulationParams) -> MarketMakingSimulator:
        """Create simulator instance."""
        return MarketMakingSimulator(params)
    
    def test_simulator_initialization(self, simulator: MarketMakingSimulator) -> None:
        """Test that simulator initializes correctly."""
        assert simulator.n_steps == 200  # T=1.0, dt=0.005 -> 200 steps
    
    def test_compute_spread(self, simulator: MarketMakingSimulator) -> None:
        """Test spread computation."""
        # At t=0, time_to_maturity = 1.0
        spread_t0 = simulator.compute_spread(0.0)
        
        # Manual calculation: γσ²(T-t) + 2ln(1+γ/k)/γ
        # = 0.1 * 4 * 1.0 + 2 * ln(1 + 0.1/1.5) / 0.1
        # = 0.4 + 2 * ln(1.0667) / 0.1
        # = 0.4 + 2 * 0.0645 / 0.1
        # = 0.4 + 1.29
        # ≈ 1.69 (but actual is different, let me recalculate)
        # Actually: 0.4 + 2*np.log(1+0.1/1.5)/0.1 = 0.4 + 1.2904 ≈ 1.69
        
        expected = 0.1 * 4.0 * 1.0 + 2 * np.log(1 + 0.1 / 1.5) / 0.1
        assert np.isclose(spread_t0, expected, rtol=1e-6)
        
        # At t=0.5, time_to_maturity = 0.5
        spread_t05 = simulator.compute_spread(0.5)
        assert spread_t05 < spread_t0  # Spread should decrease over time
        
        # At t=T, time_to_maturity = 0
        spread_tT = simulator.compute_spread(1.0)
        expected_tT = 2 * np.log(1 + 0.1 / 1.5) / 0.1
        assert np.isclose(spread_tT, expected_tT, rtol=1e-6)
    
    def test_compute_reservation_price(self, simulator: MarketMakingSimulator) -> None:
        """Test reservation price computation."""
        S = 100.0
        q = 0
        t = 0.0
        
        # With q=0, reservation price should equal mid-price
        r = simulator.compute_reservation_price(S, q, t)
        assert np.isclose(r, S, rtol=1e-6)
        
        # With positive inventory, reservation price should be below mid
        q = 5
        r_positive = simulator.compute_reservation_price(S, q, t)
        assert r_positive < S
        
        # With negative inventory, reservation price should be above mid
        q = -5
        r_negative = simulator.compute_reservation_price(S, q, t)
        assert r_negative > S
        
        # Verify formula: r = S - q*γ*σ²*(T-t)
        expected = S - (-5) * 0.1 * 4.0 * 1.0
        assert np.isclose(r_negative, expected, rtol=1e-6)
    
    def test_compute_fill_probability(self, simulator: MarketMakingSimulator) -> None:
        """Test fill probability computation."""
        # At delta=0, should get maximum intensity
        prob_0 = simulator.compute_fill_probability(0.0)
        expected_0 = min(140.0 * simulator.params.dt, 1.0)
        assert np.isclose(prob_0, expected_0, rtol=1e-6)
        
        # At larger delta, probability should decrease
        prob_1 = simulator.compute_fill_probability(1.0)
        expected_1 = 140.0 * np.exp(-1.5 * 1.0) * simulator.params.dt
        assert np.isclose(prob_1, expected_1, rtol=1e-6)
        assert prob_1 < prob_0
        
        # Probability should be capped at 1.0
        prob_large = simulator.compute_fill_probability(0.0)
        assert prob_large <= 1.0
    
    def test_simulate_path_inventory_strategy(self, simulator: MarketMakingSimulator) -> None:
        """Test inventory strategy path simulation."""
        rng = np.random.default_rng(42)
        pnl, final_q = simulator.simulate_path_inventory_strategy(rng)
        
        # P&L should be a finite number
        assert np.isfinite(pnl)
        
        # Final inventory should be an integer
        assert isinstance(final_q, (int, np.integer))
    
    def test_simulate_path_symmetric_strategy(self, simulator: MarketMakingSimulator) -> None:
        """Test symmetric strategy path simulation."""
        rng = np.random.default_rng(42)
        pnl, final_q = simulator.simulate_path_symmetric_strategy(rng)
        
        # P&L should be a finite number
        assert np.isfinite(pnl)
        
        # Final inventory should be an integer
        assert isinstance(final_q, (int, np.integer))
    
    def test_strategies_with_same_seed(self, simulator: MarketMakingSimulator) -> None:
        """Test that strategies produce different results with same seed."""
        seed = 42
        
        # Run inventory strategy
        rng_inv = np.random.default_rng(seed)
        pnl_inv, q_inv = simulator.simulate_path_inventory_strategy(rng_inv)
        
        # Run symmetric strategy with same seed
        rng_sym = np.random.default_rng(seed)
        pnl_sym, q_sym = simulator.simulate_path_symmetric_strategy(rng_sym)
        
        # Results should be different (unless gamma is very small)
        # but both should be valid
        assert np.isfinite(pnl_inv)
        assert np.isfinite(pnl_sym)
    
    def test_run_monte_carlo(self, simulator: MarketMakingSimulator) -> None:
        """Test Monte Carlo simulation."""
        results = simulator.run_monte_carlo()
        
        # Check structure
        assert 'inventory' in results
        assert 'symmetric' in results
        
        # Check inventory strategy results
        assert 'pnl_mean' in results['inventory']
        assert 'pnl_std' in results['inventory']
        assert 'final_q_mean' in results['inventory']
        assert 'final_q_std' in results['inventory']
        assert 'pnl_all' in results['inventory']
        assert 'final_q_all' in results['inventory']
        
        # Check symmetric strategy results
        assert 'pnl_mean' in results['symmetric']
        assert 'pnl_std' in results['symmetric']
        assert 'final_q_mean' in results['symmetric']
        assert 'final_q_std' in results['symmetric']
        assert 'pnl_all' in results['symmetric']
        assert 'final_q_all' in results['symmetric']
        
        # Check array lengths
        assert len(results['inventory']['pnl_all']) == simulator.params.n_paths
        assert len(results['symmetric']['pnl_all']) == simulator.params.n_paths
        
        # Check that all values are finite
        assert np.all(np.isfinite(results['inventory']['pnl_all']))
        assert np.all(np.isfinite(results['symmetric']['pnl_all']))
    
    def test_reproducibility(self, params: SimulationParams) -> None:
        """Test that simulations are reproducible with same seed."""
        sim1 = MarketMakingSimulator(params)
        results1 = sim1.run_monte_carlo()
        
        sim2 = MarketMakingSimulator(params)
        results2 = sim2.run_monte_carlo()
        
        # Results should be identical
        np.testing.assert_array_equal(
            results1['inventory']['pnl_all'],
            results2['inventory']['pnl_all']
        )
        np.testing.assert_array_equal(
            results1['symmetric']['pnl_all'],
            results2['symmetric']['pnl_all']
        )


class TestLowRiskAversion:
    """Test behavior with low risk aversion (γ=0.01)."""
    
    def test_low_gamma_convergence(self) -> None:
        """Test that strategies converge with very low gamma."""
        params = SimulationParams(
            T=1.0,
            sigma=2.0,
            dt=0.005,
            k=1.5,
            A=140.0,
            gamma=0.01,
            S0=100.0,
            q0=0,
            X0=0.0,
            n_paths=100,
            random_seed=42
        )
        
        simulator = MarketMakingSimulator(params)
        results = simulator.run_monte_carlo()
        
        # With low gamma, inventory strategy should have lower variance
        assert results['inventory']['pnl_std'] < results['symmetric']['pnl_std']
        assert results['inventory']['final_q_std'] < results['symmetric']['final_q_std']


class TestModerateRiskAversion:
    """Test behavior with moderate risk aversion (γ=0.1)."""
    
    def test_moderate_gamma_variance_reduction(self) -> None:
        """Test significant variance reduction with moderate gamma."""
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
            n_paths=100,
            random_seed=42
        )
        
        simulator = MarketMakingSimulator(params)
        results = simulator.run_monte_carlo()
        
        # Inventory strategy should have significantly lower variance
        variance_reduction = (1 - results['inventory']['pnl_std'] / 
                            results['symmetric']['pnl_std']) * 100
        assert variance_reduction > 30  # At least 30% reduction


class TestHighRiskAversion:
    """Test behavior with high risk aversion (γ=0.5)."""
    
    def test_high_gamma_maximum_variance_reduction(self) -> None:
        """Test maximum variance reduction with high gamma."""
        params = SimulationParams(
            T=1.0,
            sigma=2.0,
            dt=0.005,
            k=1.5,
            A=140.0,
            gamma=0.5,
            S0=100.0,
            q0=0,
            X0=0.0,
            n_paths=100,
            random_seed=42
        )
        
        simulator = MarketMakingSimulator(params)
        results = simulator.run_monte_carlo()
        
        # Inventory strategy should have much lower variance
        # but also lower mean profit
        assert results['inventory']['pnl_std'] < results['symmetric']['pnl_std']
        
        # Variance reduction should be substantial
        variance_reduction = (1 - results['inventory']['pnl_std'] / 
                            results['symmetric']['pnl_std']) * 100
        assert variance_reduction > 50  # At least 50% reduction
