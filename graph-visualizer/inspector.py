
import networkx as nx
import sys

GRAPH_PATH = "/Users/Адам_Memory/Входящие/SANDBOX_Y64_GRAPH.graphml"
NODE_ID_TO_INSPECT = "ева" # Let's inspect the 'eva' node

print(f"--- Inspecting Node Attributes in {GRAPH_PATH} ---")

try:
    # Load the graph
    G = nx.read_graphml(GRAPH_PATH)
    print("Graph loaded successfully.")

    # Check if the node exists
    if G.has_node(NODE_ID_TO_INSPECT):
        print(f"\nNode '{NODE_ID_TO_INSPECT}' found. Inspecting its data dictionary:")
        
        # Get the data dictionary for the specific node
        node_data = G.nodes[NODE_ID_TO_INSPECT]
        
        # Print all key-value pairs
        for key, value in node_data.items():
            print(f"  - Attribute Key: '{key}', Value: '{value}'")
            
    else:
        print(f"Error: Node '{NODE_ID_TO_INSPECT}' not found in the graph.")

except Exception as e:
    print(f"An error occurred: {e}", file=sys.stderr)

print("\n--- Inspection Complete ---")
