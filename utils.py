import logging
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

def setup_logging():
    logging.basicConfig(filename='outputs/full_logs.txt', level=logging.INFO, format='%(asctime)s - %(message)s')

def log_message(msg):
    logging.info(msg)

def visualize_graph(G, filepath):
    if not G.nodes():
        log_message("Warning: No nodes in graph to visualize")
        return
    
    # Use pos from node attributes
    pos = nx.get_node_attributes(G, 'pos')
    if not pos:  # Fallback to spring layout if pos is missing
        pos = nx.spring_layout(G)
    
    nx.draw(G, pos, with_labels=True)

    plt.savefig(filepath, dpi=300)
    plt.close()