import networkx as nx

def validate(G, parsed_data):
    issues = []
    
    # Duplicate IPs in same VLAN
    ip_vlan_map = {}
    for node, data in G.nodes(data=True):
        key = (data.get('vlan'), data.get('ip'))
        if key in ip_vlan_map and key[1]:  # Ignore None IPs
            issues.append(f"Duplicate IP {data['ip']} in VLAN {data['vlan']} (nodes: {ip_vlan_map[key]}, {node})")
        ip_vlan_map[key] = node
    
    # Incorrect VLAN labels
    for u, v in G.edges():
        if G.nodes[u]['vlan'] != G.nodes[v]['vlan']:
            issues.append(f"Incorrect VLAN mismatch on link {u}-{v}: {G.nodes[u]['vlan']} vs {G.nodes[v]['vlan']}")
    
    # Wrong gateway
    for node, data in G.nodes(data=True):
        if data.get('gateway') and data.get('gateway') != data.get('ip', '').rsplit('.', 1)[0] + '.1':
            issues.append(f"Incorrect gateway on {node}: {data['gateway']} (expected .1 in subnet)")
    
    # MTU mismatches
    for u, v, edge_data in G.edges(data=True):
        if G.nodes[u]['mtu'] != G.nodes[v]['mtu']:
            issues.append(f"MTU mismatch on link {u}-{v}: {G.nodes[u]['mtu']} vs {G.nodes[v]['mtu']} (may cause packet drops)")
    
    # Network loops
    try:
        cycles = list(nx.simple_cycles(G))
        if cycles:
            issues.append(f"Network loops detected: {cycles}")
    except:
        pass
    
    # Optimization: Node aggregation
    for node in G.nodes():
        if G.degree(node) <= 1 and G.nodes[node]['type'] != 'endpoint':
            issues.append(f"Optimize: Aggregate low-connection node {node}")
    
    # Protocol recommendations
    if len(G.nodes()) > 5 or any('external' in data.get('protocols', []) for _, data in G.nodes(data=True)):
        issues.append("Recommend BGP over OSPF for large/external networks")
    else:
        issues.append("OSPF sufficient for this internal network")
    
    return issues