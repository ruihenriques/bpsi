class Graph(Plot):

    def __init__(self, metric, variable, language="EN", filters=None, top_n=None):
        
        super().__init__(language, metric, variable, rel_freq=False, filters=filters)
        self.top_n = top_n
        
    def plot_graph(self, df, img_path=None):
        
        # Initialize the graph
        G = nx.Graph()
        
        # Dictionary to keep track of the number of connections (edges) between nodes
        edge_weight = dict()
        
        # Process each list to add nodes and edges
        print(df)
        for _, row in df.iterrows():
            
            k, v = row[self.variable].split(","), row[self.metric]
            for i in range(len(k)):
                for j in range(i + 1, len(k)):
                    node1, node2 = k[i], k[j]
                    G.add_edge(node1, node2)
                    try:
                        edge_weight[(node1, node2)] += v
                    except KeyError:
                        edge_weight[(node1, node2)] = v
        
        # Get the top_n strongest edges
        sorted_edges = sorted(edge_weight.items(), key=lambda x: x[1], reverse=True)
        max_edge = sorted_edges[0][1]
        
        if self.top_n is not None:
            sorted_edges = sorted_edges[:self.top_n]
        
        # Create a subgraph with the top_n edges
        H = nx.Graph()
        for (node1, node2), weight in sorted_edges:
            H.add_edge(node1, node2, weight=weight)
        
        # Dictionary to keep track of node degrees for node size
        node_degree = dict(H.degree)
        
        # Create a list of node sizes (based on degree)
        node_sizes = [node_degree[node] for node in H.nodes()]
        
        # Create a list of edge widths (based on shared lists)
        edge_widths = [log(1 + H[u][v]['weight'] / max_edge) for u, v in H.edges()]
        
        # Assign a unique color to each node
        node_colors = [plt.cm.tab20(i / len(H.nodes())) for i in range(len(H.nodes()))]
        
        # Draw the graph
        pos = nx.circular_layout(H)
        print(node_sizes)
        print(edge_widths)
        nx.draw(H, pos, with_labels=True, node_size=node_sizes, width=edge_widths, node_color=node_colors, edge_color='gray')
        
        # Draw edge labels
        edge_labels = {(u, v): H[u][v]['weight'] for u, v in H.edges()}
        nx.draw_networkx_edge_labels(H, pos, edge_labels=edge_labels)
            
        self.plot_or_save(plt, img_path=img_path)