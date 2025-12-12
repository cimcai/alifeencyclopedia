# Visualization Guide

## Simulation State Visualization

Plot 2D simulation states:

```python
from analysis.visualization import SimulationPlotter

plotter = SimulationPlotter()
plotter.plot_simulation_state(
    state=sim.get_state(),
    title="Conway's Game of Life",
    save_path='output.png'
)
```

## Metrics Time Series

Plot metrics over time:

```python
plotter.plot_metrics_time_series(
    metrics={
        'entropy': sim.metrics['entropy']['shannon_entropy'],
        'energy': sim.metrics['energy']['estimated_joules']
    },
    title="Metrics Over Time"
)
```

## Parameter Space Visualization

Create parameter space heatmaps:

```python
plotter.plot_parameter_space(
    data=results_df,
    x_param='density',
    y_param='width',
    metric='total_energy_j',
    title="Energy vs Parameters"
)
```

## Phase Diagrams

Plot phase diagrams showing transitions:

```python
plotter.plot_phase_diagram(
    data=results_df,
    param_col='density',
    metric_col='final_entropy',
    title="Entropy Phase Diagram"
)
```

## Trade-off Visualization

Visualize trade-offs between metrics:

```python
plotter.plot_tradeoff(
    data=results_df,
    metric1='total_energy_j',
    metric2='final_entropy',
    title="Energy vs Entropy Trade-off"
)
```

## Comparative Analysis

Compare metrics across simulations:

```python
results_dict = {
    'Conway2D': conway_metrics,
    'Boids': boids_metrics,
    'Tierra': tierra_metrics
}

plotter.plot_comparative_metrics(
    results_dict=results_dict,
    metric_name='total_energy_j',
    title="Energy Comparison"
)
```

## Animations

Create animations from state sequences:

```python
states = [sim.get_state() for _ in range(100)]
plotter.create_animation(
    states=states,
    interval=100,
    title="Simulation Animation",
    save_path='animation.gif'
)
```

