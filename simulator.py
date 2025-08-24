import multiprocessing as mp
import time
import networkx as nx
from utils import log_message

def device_process(device_id, G, conn, stats_queue):
    log_message(f"{device_id}: Starting (Type: {G.nodes[device_id]['type']})")
    
    # Day-1: Neighbor discovery
    for neighbor in list(G.neighbors(device_id)):
        msg = f"Discovery from {device_id} (ARP-like)"
        conn.send((neighbor, msg))
    
    # Process incoming and simulate MTU impact
    while True:
        if conn.poll(0.1):
            sender, msg = conn.recv()
            mtu_u = G.nodes[device_id]['mtu']
            mtu_v = G.nodes[sender]['mtu']
            if mtu_u != mtu_v:
                log_message(f"{device_id}: Dropped packet from {sender} due to MTU mismatch ({mtu_u} vs {mtu_v})")
            else:
                log_message(f"{device_id}: Received {msg} from {sender}")
                stats_queue.put({device_id: {'packets_received': 1}})
        time.sleep(0.1)

def run_simulation(G):
    processes = {}
    connections = {}
    stats_queue = mp.Queue()
    
    for node in G.nodes():
        parent_conn, child_conn = mp.Pipe()
        p = mp.Process(target=device_process, args=(node, G, child_conn, stats_queue))
        p.start()
        processes[node] = p
        connections[node] = parent_conn
    
    time.sleep(3)
    
    # Fault injection
    if G.has_edge('R1', 'R2'):
        G.remove_edge('R1', 'R2')
        log_message("Fault injected: Removed link R1-R2")
        affected = [n for n in G.nodes() if not nx.has_path(G, 'R1', n)]
        log_message(f"Affected by failure: {affected}")
    
    input("Press Enter to pause simulation...")
    for p in processes.values():
        p.terminate()
    input("Edit configs if needed, then press Enter to resume...")
    log_message("Simulation resumed")
    
    stats = {}
    while not stats_queue.empty():
        stat = stats_queue.get()
        for k, v in stat.items():
            stats[k] = stats.get(k, 0) + v['packets_received']
    
    with open('outputs/simulation_logs.txt', 'a') as f:
        f.write(f"Node Stats - Packets Received: {stats}\n")
    
    for p in processes.values():
        p.join()