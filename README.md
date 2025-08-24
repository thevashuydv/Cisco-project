# Full-Fledged Network Tool for Cisco VIP 2025

## Overview
Complete implementation: Topology from configs, detailed validation/optimization, load balancing with app types, multithreaded simulation with IPC, faults, pause/resume. Matches provided diagram with primary/backup paths.

## Requirements
- Python 3+
- pip install -r requirements.txt

## Usage
1. Add configs to configs/ (dumps + endpoints.yaml for apps/loads).
2. Run: python main.py configs/ --simulate
3. Outputs: report.txt (issues/recs), topology.png (matches diagram), simulation_logs.txt, full_logs.txt.

## Features
- Topology: Hierarchical, manual layout, primary/backup paths, interface labels.
- Validation: Duplicates, VLAN/gateway errors, MTU mismatches with impact, loops, aggregations, protocols.
- Load mgmt: App-based loads, specific bandwidth upgrades.
- Simulation: Day-1/2, faults, MTU impact logs, stats.