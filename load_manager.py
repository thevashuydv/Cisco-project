import yaml
import os
import networkx as nx

def load_app_types(yaml_path):
    if not os.path.exists(yaml_path):
        return {}
    with open(yaml_path, 'r') as f:
        return yaml.safe_load(f)

def check_load(G, app_types, default_regular=100, default_peak=500):
    recs = []
    for u, v, data in G.edges(data=True):
        bw = int(data.get('bandwidth', 1000))
        
        # Consider app types for loads
        load_regular = default_regular
        load_peak = default_peak
        for node in [u, v]:
            if node in app_types:
                app = app_types[node].get('app', 'data')
                if app == 'video':
                    load_peak += 300  # Example adjustment
                elif app == 'voice':
                    load_regular += 50
        
        if bw < load_regular:
            recs.append(f"Link {u}-{v} insufficient for regular load ({bw} < {load_regular}); upgrade capacity")
        if bw < load_peak:
            alt_paths = list(nx.all_simple_paths(G, u, v))  # Find alternatives
            if len(alt_paths) > 1:
                recs.append(f"Link {u}-{v} overload at peak ({bw} < {load_peak}); balance to secondary paths: {alt_paths[1]}")
            else:
                recs.append(f"Link {u}-{v} overload at peak; no secondary paths - add redundancy")
    
    return recs