#!/usr/bin/env python3
"""Simple experiment runner that works with minimal dependencies"""

import json
import sys
from pathlib import Path
from datetime import datetime

# Add current directory to path
sys.path.insert(0, '.')

# Import simulations (they may have dependencies, but we'll handle errors)
simulations_to_run = [
    ('conway_2d', 'simulations.conway', 'Conway2D'),
    ('conway_3d', 'simulations.conway', 'Conway3D'),
    ('rule110', 'simulations.cellular_automata', 'Rule110'),
    ('boids', 'simulations.boids', 'Boids'),
]

results = {}
output_dir = Path('data/processed')
output_dir.mkdir(parents=True, exist_ok=True)

print("Running simulations...")
print("=" * 60)

for sim_name, module_name, class_name in simulations_to_run:
    try:
        print(f"\nRunning {sim_name}...")
        module = __import__(module_name, fromlist=[class_name])
        sim_class = getattr(module, class_name)
        
        # Simple config
        if sim_name == 'conway_2d':
            config = {'width': 30, 'height': 30, 'density': 0.3}
        elif sim_name == 'conway_3d':
            config = {'width': 15, 'height': 15, 'depth': 15, 'density': 0.2}
        elif sim_name == 'rule110':
            config = {'width': 50, 'density': 0.5}
        elif sim_name == 'boids':
            config = {'num_boids': 20, 'width': 400, 'height': 300}
        else:
            config = {}
        
        sim = sim_class(config=config)
        sim.run(steps=50, collect_metrics=True)
        
        metrics = sim.get_metrics_summary()
        results[sim_name] = {
            'config': config,
            'metrics': metrics,
            'status': 'success'
        }
        
        print(f"  ✓ Completed {sim_name}")
        print(f"    Steps: {metrics.get('total_steps', 0)}")
        print(f"    CPU Time: {metrics.get('total_cpu_time', 0):.4f}s")
        print(f"    Avg Entropy: {metrics.get('avg_entropy', 0):.4f}")
        
    except Exception as e:
        print(f"  ✗ Error running {sim_name}: {e}")
        results[sim_name] = {
            'status': 'error',
            'error': str(e)
        }

print("\n" + "=" * 60)
print("Saving results...")

# Save results
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
results_file = output_dir / f"experiment_results_{timestamp}.json"

with open(results_file, 'w') as f:
    json.dump(results, f, indent=2, default=str)

print(f"\n✓ Results saved to: {results_file}")
print(f"\nResults location: {output_dir.absolute()}")
print("\nSummary:")
print("-" * 60)
for sim_name, result in results.items():
    status = result.get('status', 'unknown')
    if status == 'success':
        metrics = result.get('metrics', {})
        print(f"{sim_name:20s} | Steps: {metrics.get('total_steps', 0):4d} | "
              f"Time: {metrics.get('total_cpu_time', 0):6.4f}s | "
              f"Entropy: {metrics.get('avg_entropy', 0):6.4f}")
    else:
        print(f"{sim_name:20s} | Status: {status}")

