class Graph(Plot):

    def __init__(self, metric, variable, language="EN", filters=None, top_n=None):
        
        super().__init__(language, metric, variable, rel_freq=False, filters=filters)
        self.top_n = top_n
        
    def plot_graph(self, df, img_path=None):
        
        def create_or_add(dict, k, v):
            try:
                dict[k] += v
            except KeyError:
                dict[k] = v
        
        # Dictionary to keep track of the number of connections (edges) between nodes
        node_sizes = dict()
        edge_weights = dict()
        
        # Process each list to add nodes and edges
        print(df)
        for _, row in df.iterrows():
            k, v = row[self.variable].split(","), row[self.metric]
            for i in range(len(k)):
                for j in range(i + 1, len(k)):
                    node1, node2 = k[i], k[j]
                    
                    create_or_add(node_sizes, node1, v)
                    create_or_add(node_sizes, node2, v)
                    create_or_add(edge_weights, (node1, node2), v)
        
        # Get the top_n strongest edges
        sorted_edges = sorted(edge_weights.items(), key=lambda x: x[1], reverse=True)
        max_edge = sorted_edges[0][1]
        
        if self.top_n is not None:
            sorted_edges = sorted_edges[:self.top_n]
        
        # Initialize the graph
        G = nx.Graph()
        for (node1, node2), weight in sorted_edges:
            G.add_edge(node1, node2, weight=weight)
            
        node_sizes = node_sizes.values()
        max_node = max(node_sizes)
        node_sizes = [log(1 + x / max_node) for x in node_sizes]
        
        # Create a list of edge widths (based on shared lists)
        edge_widths = [log(1 + G[u][v]['weight'] / max_edge) for u, v in G.edges()]
        
        # Assign a unique color to each node
        node_colors = [plt.cm.tab20(i / len(G.nodes())) for i in range(len(G.nodes()))]
        
        # Draw the graph
        pos = nx.circular_layout(G)
        print(node_sizes)
        nx.draw(G, pos, with_labels=True, node_size=node_sizes, width=edge_widths, node_color=node_colors, edge_color="gray")
        
        # Draw edge labels
        edge_labels = {(u, v): G[u][v]['weight'] for u, v in G.edges()}
        nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels)
            
        self.plot_or_save(plt, img_path=img_path)
        
        G.clear()