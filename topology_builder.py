import networkx as nx

def build_topology(parsed_data):
    G = nx.Graph()
    
    # Layout information
    layout = {
        'R1': {'pos': (0, 2)},
        'R2': {'pos': (-1, 1)},
        'R3': {'pos': (1, 1)},
        'S0': {'pos': (0, 0)},
    }

    for device_id, device_data in parsed_data.items():
        attrs = device_data.copy()
        attrs['mtu'] = '1500'  # Add default mtu
        if device_id in layout:
            attrs.update(layout[device_id])
        G.add_node(device_id, **attrs)

    # Add edges based on neighbors
    for device_id, device_data in parsed_data.items():
        for neighbor in device_data.get('neighbors', []):
            if G.has_node(neighbor):
                G.add_edge(device_id, neighbor)

    # Set hierarchy
    for node in G.nodes():
        if G.nodes[node].get('type') == 'router':
            G.nodes[node]['level'] = 'core'
        elif G.nodes[node].get('type') == 'switch':
            G.nodes[node]['level'] = 'distribution'
        else:
            G.nodes[node]['level'] = 'access'
            
    return G