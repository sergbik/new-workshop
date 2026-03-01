import os
import re
import sys
import networkx as nx
import argparse

def build_graph_from_vault(vault_path):
    """
    Scans a directory for markdown files and builds a directed graph
    based on wikilinks.
    """
    link_pattern = re.compile(r'\[\[(.*?)\]\]')
    G = nx.DiGraph()
    
    md_files = []
    for root, _, files in os.walk(vault_path):
        for file in files:
            if file.endswith('.md'):
                md_files.append(os.path.join(root, file))

    for file_path in md_files:
        G.add_node(os.path.basename(file_path))

    for file_path in md_files:
        source_node = os.path.basename(file_path)
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                matches = link_pattern.findall(content)
                for match in matches:
                    target_node = match.split('|')[0].strip()
                    if not '.' in os.path.basename(target_node):
                        target_node += ".md"
                    
                    if G.has_node(target_node):
                        G.add_edge(source_node, target_node)
                    else:
                        print(f"  - Warning: Link to non-existent node '{target_node}' in file '{source_node}'. Ignoring.", file=sys.stderr)
        except Exception as e:
            print(f"Error reading file {file_path}: {e}", file=sys.stderr)
            
    return G

def analyze_graph_structure(G):
    """Analyzes the graph and prints key structural information."""
    if G.number_of_nodes() == 0:
        print("Graph is empty, nothing to analyze.")
        return

    print("\n--- Structural Analysis ---")

    # Analyze nodes with 'importance'
    nodes_with_importance = []
    for node_id, data in G.nodes(data=True):
        importance_val = data.get('importance')
        if importance_val is not None:
            label = data.get('label', node_id)
            nodes_with_importance.append((label, importance_val))

    if nodes_with_importance:
        print(f"\nFound {len(nodes_with_importance)} nodes with 'importance' attribute. Examples:")
        # We cannot sort by importance if it's text, so we just show the first ones found.
        for label, importance in nodes_with_importance[:20]:
            print(f"  - Node: {label}, Importance: '{importance}'")
    else:
        print("\nNo nodes with an 'importance' attribute found.")

    # Analyze edges with 'relation_type' == 'resonates_with'
    resonates_edges = []
    for source, target, data in G.edges(data=True):
        relation_type = data.get('relation_type')
        if relation_type == 'resonates_with':
             source_label = G.nodes[source].get('label', source)
             target_label = G.nodes[target].get('label', target)
             resonates_edges.append((source_label, target_label))

    if resonates_edges:
        print(f"\nFound {len(resonates_edges)} 'resonates_with' edges. Examples:")
        for source, target in resonates_edges[:15]:
            print(f"  - '{source}' -> '{target}'")
    else:
        print("\nNo 'resonates_with' edges found.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Analyze a knowledge graph from an Obsidian vault or a GraphML file.")
    parser.add_argument('--file', type=str, help="Path to a specific .graphml file to analyze.", default=None)
    args = parser.parse_args()
    
    graph = None

    if args.file:
        print(f"Loading graph from file: {args.file}")
        if not os.path.exists(args.file):
            print(f"Error: GraphML file not found at {args.file}", file=sys.stderr)
            sys.exit(1)
        try:
            graph = nx.read_graphml(args.file)
        except Exception as e:
            print(f"Error reading GraphML file: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        # Default behavior: build from Obsidian vault
        vault_path = "/Users/Адам_Memory/"
        if not os.path.isdir(vault_path):
            print(f"Error: Vault directory not found at {vault_path}", file=sys.stderr)
            sys.exit(1)
        print(f"Building graph from vault at: {vault_path}\n")
        graph = build_graph_from_vault(vault_path)

    if graph:
        # Print stats
        print("\n--- Graph Info ---")
        print(f"Graph has {graph.number_of_nodes()} nodes.")
        print(f"Graph has {graph.number_of_edges()} edges.")

        # Analyze graph structure
        analyze_graph_structure(graph)
    
    print("\n--- Process Finished ---")
