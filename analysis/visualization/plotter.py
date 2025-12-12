"""Visualization pipeline for simulations and metrics"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.colors import LinearSegmentedColormap
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from typing import Dict, Any, List, Optional, Tuple
import pandas as pd


class SimulationPlotter:
    """Visualization tools for simulations and metrics"""
    
    def __init__(self, style: str = 'default'):
        """
        Initialize plotter
        
        Args:
            style: Matplotlib style ('default', 'dark', 'seaborn')
        """
        self.style = style
        if style == 'dark':
            plt.style.use('dark_background')
        elif style == 'seaborn':
            try:
                plt.style.use('seaborn-v0_8')
            except:
                plt.style.use('seaborn')
    
    def plot_simulation_state(self, state: np.ndarray, 
                              title: str = "Simulation State",
                              cmap: str = 'viridis',
                              save_path: Optional[str] = None):
        """
        Plot 2D simulation state
        
        Args:
            state: 2D array representing state
            title: Plot title
            cmap: Colormap name
            save_path: Path to save figure (if None, shows plot)
        """
        fig, ax = plt.subplots(figsize=(10, 10))
        
        if len(state.shape) == 2:
            im = ax.imshow(state, cmap=cmap, origin='lower')
            plt.colorbar(im, ax=ax)
        elif len(state.shape) == 1:
            ax.plot(state)
        
        ax.set_title(title)
        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
        else:
            plt.show()
        
        plt.close()
    
    def plot_3d_state(self, state: np.ndarray,
                     title: str = "3D Simulation State",
                     save_path: Optional[str] = None):
        """
        Plot 3D simulation state
        
        Args:
            state: 3D array representing state
            title: Plot title
            save_path: Path to save figure
        """
        fig = go.Figure(data=go.Volume(
            x=state.flatten(),
            y=np.tile(np.arange(state.shape[1]), state.shape[0] * state.shape[2]),
            z=np.repeat(np.arange(state.shape[0]), state.shape[1] * state.shape[2]),
            value=state.flatten(),
            isomin=state.min(),
            isomax=state.max(),
            opacity=0.1,
            surface_count=10
        ))
        
        fig.update_layout(title=title)
        
        if save_path:
            fig.write_html(save_path)
        else:
            fig.show()
    
    def plot_metrics_time_series(self, metrics: Dict[str, List[float]],
                               title: str = "Metrics Over Time",
                               save_path: Optional[str] = None):
        """
        Plot metrics as time series
        
        Args:
            metrics: Dictionary mapping metric names to value lists
            title: Plot title
            save_path: Path to save figure
        """
        fig, axes = plt.subplots(len(metrics), 1, figsize=(12, 4 * len(metrics)))
        
        if len(metrics) == 1:
            axes = [axes]
        
        for idx, (name, values) in enumerate(metrics.items()):
            axes[idx].plot(values)
            axes[idx].set_title(name)
            axes[idx].set_xlabel('Time Step')
            axes[idx].set_ylabel('Value')
            axes[idx].grid(True, alpha=0.3)
        
        plt.suptitle(title)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
        else:
            plt.show()
        
        plt.close()
    
    def plot_parameter_space(self, data: pd.DataFrame,
                           x_param: str,
                           y_param: str,
                           metric: str,
                           title: Optional[str] = None,
                           save_path: Optional[str] = None):
        """
        Plot 2D parameter space as heatmap
        
        Args:
            data: DataFrame with parameter and metric columns
            x_param: X-axis parameter name
            y_param: Y-axis parameter name
            metric: Metric to visualize
            title: Plot title
            save_path: Path to save figure
        """
        if title is None:
            title = f"{metric} vs {x_param} and {y_param}"
        
        fig = px.density_heatmap(
            data,
            x=x_param,
            y=y_param,
            z=metric,
            title=title,
            color_continuous_scale='Viridis'
        )
        
        if save_path:
            fig.write_html(save_path)
        else:
            fig.show()
    
    def plot_phase_diagram(self, data: pd.DataFrame,
                         param_col: str,
                         metric_col: str,
                         title: Optional[str] = None,
                         save_path: Optional[str] = None):
        """
        Plot phase diagram showing transitions
        
        Args:
            data: DataFrame with results
            param_col: Parameter column name
            metric_col: Metric column name
            title: Plot title
            save_path: Path to save figure
        """
        if title is None:
            title = f"Phase Diagram: {metric_col} vs {param_col}"
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        data_sorted = data.sort_values(param_col)
        ax.plot(data_sorted[param_col], data_sorted[metric_col], 'b-', linewidth=2)
        ax.scatter(data_sorted[param_col], data_sorted[metric_col], 
                  c=data_sorted[metric_col], cmap='viridis', s=50)
        
        ax.set_xlabel(param_col)
        ax.set_ylabel(metric_col)
        ax.set_title(title)
        ax.grid(True, alpha=0.3)
        
        plt.colorbar(ax.collections[0], ax=ax)
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
        else:
            plt.show()
        
        plt.close()
    
    def plot_tradeoff(self, data: pd.DataFrame,
                     metric1: str,
                     metric2: str,
                     title: Optional[str] = None,
                     save_path: Optional[str] = None):
        """
        Plot trade-off between two metrics
        
        Args:
            data: DataFrame with results
            metric1: First metric name
            metric2: Second metric name
            title: Plot title
            save_path: Path to save figure
        """
        if title is None:
            title = f"Trade-off: {metric1} vs {metric2}"
        
        fig = px.scatter(
            data,
            x=metric1,
            y=metric2,
            title=title,
            color=metric1,
            size=metric2,
            hover_data=list(data.columns)
        )
        
        if save_path:
            fig.write_html(save_path)
        else:
            fig.show()
    
    def plot_comparative_metrics(self, results_dict: Dict[str, Dict[str, Any]],
                                metric_name: str,
                                title: Optional[str] = None,
                                save_path: Optional[str] = None):
        """
        Compare metrics across different simulations
        
        Args:
            results_dict: Dictionary mapping simulation names to metric dictionaries
            metric_name: Name of metric to compare
            title: Plot title
            save_path: Path to save figure
        """
        if title is None:
            title = f"Comparative {metric_name}"
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        sim_names = list(results_dict.keys())
        metric_values = [results_dict[name].get(metric_name, 0) for name in sim_names]
        
        bars = ax.bar(sim_names, metric_values)
        ax.set_ylabel(metric_name)
        ax.set_title(title)
        ax.tick_params(axis='x', rotation=45)
        
        # Color bars by value
        cmap = plt.cm.viridis
        norm = plt.Normalize(min(metric_values), max(metric_values))
        for bar, val in zip(bars, metric_values):
            bar.set_color(cmap(norm(val)))
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
        else:
            plt.show()
        
        plt.close()
    
    def create_animation(self, states: List[np.ndarray],
                        interval: int = 100,
                        title: str = "Simulation Animation",
                        save_path: Optional[str] = None):
        """
        Create animation from sequence of states
        
        Args:
            states: List of state arrays
            interval: Animation interval in milliseconds
            title: Animation title
            save_path: Path to save animation (if None, shows animation)
        """
        if len(states) == 0:
            return
        
        fig, ax = plt.subplots(figsize=(10, 10))
        
        if len(states[0].shape) == 2:
            im = ax.imshow(states[0], cmap='viridis', origin='lower', animated=True)
            plt.colorbar(im, ax=ax)
        else:
            line, = ax.plot(states[0])
        
        ax.set_title(title)
        
        def animate(frame):
            if len(states[0].shape) == 2:
                im.set_array(states[frame])
                ax.set_title(f"{title} - Frame {frame}")
            else:
                line.set_ydata(states[frame])
                ax.relim()
                ax.autoscale_view()
            return [im] if len(states[0].shape) == 2 else [line]
        
        anim = animation.FuncAnimation(
            fig, animate, frames=len(states),
            interval=interval, blit=True, repeat=True
        )
        
        if save_path:
            anim.save(save_path, writer='pillow', fps=10)
        else:
            plt.show()
        
        plt.close()

