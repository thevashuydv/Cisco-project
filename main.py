import sys
import os
import argparse
from config_parser import parse_configs
from topology_builder import build_topology
from validator import validate
from load_manager import check_load, load_app_types
from simulator import run_simulation
from utils import log_message, visualize_graph, setup_logging

def main(config_dir, simulate=False):
    setup_logging()
    log_message("Starting script...")

    if not os.path.exists('outputs'):
        os.makedirs('outputs')
    
    log_message(f"Parsing configurations from directory: {config_dir}")
    parsed_data = parse_configs(config_dir)
    
    log_message("Building topology...")
    G = build_topology(parsed_data)
    
    if G.nodes():  # Only visualize if graph has nodes
        log_message("Visualizing graph...")
        visualize_graph(G, 'outputs/topology.png')
    else:
        log_message("Error: Topology graph is empty")
    
    log_message("Validating topology...")
    issues = validate(G, parsed_data)
    with open('outputs/report.txt', 'w') as f:
        f.write("Validation Issues:\n" + "\n".join(issues) + "\n\n")
    
    log_message("Checking load...")
    app_types = load_app_types(os.path.join(config_dir, 'endpoints.yaml')) if os.path.exists(os.path.join(config_dir, 'endpoints.yaml')) else {}
    recs = check_load(G, app_types)
    with open('outputs/report.txt', 'a') as f:
        f.write("Load Recommendations:\n" + "\n".join(recs) + "\n\n")
    
    if simulate:
        log_message("Running simulation...")
        run_simulation(G)

    log_message("Script finished.")
    print("Done! Check outputs/ for report.txt, topology.png, and logs.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('config_dir', nargs='?', default='configs/')
    parser.add_argument('--simulate', action='store_true', help='Run simulation')
    args = parser.parse_args()
    main(args.config_dir, args.simulate)