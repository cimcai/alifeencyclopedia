"""Parameter space analysis for thermodynamic relationships"""

import numpy as np
from typing import Dict, Any, List, Optional, Tuple, Callable
from scipy.interpolate import griddata
from scipy.optimize import minimize
import pandas as pd


class ParameterSpaceAnalyzer:
    """Analyze thermodynamic parameter spaces"""
    
    def __init__(self):
        """Initialize parameter space analyzer"""
        self.results = []
    
    def parameter_sweep(self, simulation_class: type, 
                       param_ranges: Dict[str, List[float]],
                       steps: int = 100,
                       collect_metrics: bool = True) -> pd.DataFrame:
        """
        Perform parameter sweep over specified ranges
        
        Args:
            simulation_class: Simulation class to instantiate
            param_ranges: Dictionary mapping parameter names to value lists
            steps: Number of simulation steps
            collect_metrics: Whether to collect metrics
        
        Returns:
            DataFrame with results
        """
        results = []
        
        # Generate all parameter combinations
        param_names = list(param_ranges.keys())
        param_values = list(param_ranges.values())
        
        # Create meshgrid
        mesh = np.meshgrid(*param_values)
        combinations = np.stack([m.flatten() for m in mesh], axis=1)
        
        for combo in combinations:
            config = dict(zip(param_names, combo))
            
            # Run simulation
            sim = simulation_class(config=config)
            sim.run(steps=steps, collect_metrics=collect_metrics)
            
            # Get metrics
            metrics_summary = sim.get_metrics_summary()
            
            # Combine with parameters
            result = {**config, **metrics_summary}
            results.append(result)
        
        return pd.DataFrame(results)
    
    def find_phase_transitions(self, data: pd.DataFrame,
                              param_col: str,
                              metric_col: str,
                              threshold: Optional[float] = None) -> List[float]:
        """
        Identify phase transitions in parameter space
        
        Args:
            data: DataFrame with parameter and metric columns
            param_col: Name of parameter column
            metric_col: Name of metric column
            threshold: Threshold for detecting transitions (if None, uses derivative)
        
        Returns:
            List of parameter values at phase transitions
        """
        # Sort by parameter
        data_sorted = data.sort_values(param_col)
        
        param_values = data_sorted[param_col].values
        metric_values = data_sorted[metric_col].values
        
        # Calculate derivative
        if len(param_values) < 2:
            return []
        
        derivatives = np.diff(metric_values) / np.diff(param_values)
        
        # Find transitions (large changes in derivative)
        if threshold is None:
            threshold = np.std(derivatives) * 2
        
        transitions = []
        for i in range(len(derivatives) - 1):
            if abs(derivatives[i+1] - derivatives[i]) > threshold:
                transitions.append(param_values[i+1])
        
        return transitions
    
    def map_parameter_space(self, data: pd.DataFrame,
                           x_param: str,
                           y_param: str,
                           metric: str,
                           resolution: int = 50) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Create 2D parameter space map
        
        Args:
            data: DataFrame with results
            x_param: X-axis parameter name
            y_param: Y-axis parameter name
            metric: Metric to map
            resolution: Grid resolution
        
        Returns:
            X grid, Y grid, metric grid
        """
        x_values = data[x_param].values
        y_values = data[y_param].values
        metric_values = data[metric].values
        
        # Create grid
        x_min, x_max = x_values.min(), x_values.max()
        y_min, y_max = y_values.min(), y_values.max()
        
        x_grid = np.linspace(x_min, x_max, resolution)
        y_grid = np.linspace(y_min, y_max, resolution)
        X_grid, Y_grid = np.meshgrid(x_grid, y_grid)
        
        # Interpolate metric values
        metric_grid = griddata(
            (x_values, y_values),
            metric_values,
            (X_grid, Y_grid),
            method='cubic',
            fill_value=np.nan
        )
        
        return X_grid, Y_grid, metric_grid
    
    def find_critical_points(self, data: pd.DataFrame,
                            param_cols: List[str],
                            metric_col: str) -> Dict[str, Any]:
        """
        Find critical points (minima, maxima, saddle points) in parameter space
        
        Args:
            data: DataFrame with results
            param_cols: List of parameter column names
            metric_col: Metric column name
        
        Returns:
            Dictionary with critical points
        """
        if len(param_cols) > 2:
            # For higher dimensions, use sampling
            return self._find_critical_points_high_dim(data, param_cols, metric_col)
        
        # 2D case: use grid search
        x_col, y_col = param_cols[0], param_cols[1]
        X, Y, Z = self.map_parameter_space(data, x_col, y_col, metric_col)
        
        # Find local extrema
        from scipy.ndimage import maximum_filter, minimum_filter
        
        local_maxima = maximum_filter(Z, size=5) == Z
        local_minima = minimum_filter(Z, size=5) == Z
        
        maxima_coords = np.where(local_maxima & ~np.isnan(Z))
        minima_coords = np.where(local_minima & ~np.isnan(Z))
        
        return {
            'maxima': {
                'x': X[maxima_coords],
                'y': Y[maxima_coords],
                'value': Z[maxima_coords]
            },
            'minima': {
                'x': X[minima_coords],
                'y': Y[minima_coords],
                'value': Z[minima_coords]
            }
        }
    
    def _find_critical_points_high_dim(self, data: pd.DataFrame,
                                      param_cols: List[str],
                                      metric_col: str) -> Dict[str, Any]:
        """Find critical points in high-dimensional space"""
        # Use optimization to find extrema
        metric_values = data[metric_col].values
        
        max_idx = np.argmax(metric_values)
        min_idx = np.argmin(metric_values)
        
        return {
            'maximum': {col: data[col].iloc[max_idx] for col in param_cols},
            'minimum': {col: data[col].iloc[min_idx] for col in param_cols},
            'max_value': metric_values[max_idx],
            'min_value': metric_values[min_idx]
        }
    
    def analyze_tradeoffs(self, data: pd.DataFrame,
                         metric1: str,
                         metric2: str) -> Dict[str, Any]:
        """
        Analyze trade-offs between two metrics
        
        Args:
            data: DataFrame with results
            metric1: First metric name
            metric2: Second metric name
        
        Returns:
            Dictionary with trade-off analysis
        """
        values1 = data[metric1].values
        values2 = data[metric2].values
        
        complete = pd.notna(values1) & pd.notna(values2)
        x = np.asarray(values1[complete], dtype=float)
        y = np.asarray(values2[complete], dtype=float)
        if len(x) < 2 or np.all(x == x[0]) or np.all(y == y[0]):
            correlation = np.nan
        else:
            correlation = np.corrcoef(x, y)[0, 1]
        
        # Find Pareto frontier
        pareto_front = self._find_pareto_frontier(values1, values2)
        
        return {
            'correlation': correlation,
            'pareto_frontier': pareto_front,
            'tradeoff_strength': np.maximum(0.0, -correlation)
        }
    
    def _find_pareto_frontier(self, values1: np.ndarray, 
                              values2: np.ndarray) -> np.ndarray:
        """Find Pareto frontier (assuming both should be minimized)"""
        complete = np.flatnonzero(pd.notna(values1) & pd.notna(values2))
        pareto_indices = []

        for i in complete:
            for j in complete:
                if (values1[j] <= values1[i] and values2[j] <= values2[i]
                        and (values1[j] < values1[i] or values2[j] < values2[i])):
                    break
            else:
                pareto_indices.append(i)

        return np.array(pareto_indices, dtype=int)
    
    def calculate_entropy_production(self, data: pd.DataFrame,
                                     param_col: str,
                                     entropy_col: str) -> pd.DataFrame:
        """
        Calculate entropy production rate
        
        Args:
            data: DataFrame with results
            param_col: Parameter column name
            entropy_col: Entropy column name
        
        Returns:
            DataFrame with entropy production rates
        """
        data_sorted = data.sort_values(param_col)
        
        param_values = data_sorted[param_col].values
        entropy_values = data_sorted[entropy_col].values
        
        # Calculate derivative
        entropy_diff = np.diff(entropy_values)
        param_diff = np.diff(param_values)
        
        # Avoid division by zero
        param_diff[param_diff == 0] = 1e-10
        
        production_rates = entropy_diff / param_diff
        
        result = data_sorted.copy()
        result['entropy_production_rate'] = np.concatenate([[0], production_rates])
        
        return result

