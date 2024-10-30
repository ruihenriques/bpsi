from abc import ABC, abstractmethod
import matplotlib.pyplot as plt
from scipy.stats import linregress, t
from mappings import *
import networkx as nx

class Plot(ABC):
    
    def __init__(self, language, metric, variable, rel_freq=False,
                 filters=None, divide_by=None, plot_colours=None, polypharmacy=False):

        self.language = language
        self.metric = metric
        self.variable = variable
        self.rel_freq = rel_freq
        self.filters = filters
        self.divide_by = divide_by
        self.plot_colours = plot_colours
        self.polypharmacy = polypharmacy
        
        self.metric_str = metric_map[self.language][self.metric]
        self.variable_str = variable_map[self.language][self.variable]
        self.title = self.get_plot_title(self.metric_str, self.variable_str)
        
        plt.rcParams['figure.dpi'] = 200
    
    def get_plot_title(self, metric_str, variable_str):
        if self.language == "EN":
            by_str, and_str = "by", "and"
        else:
            by_str, and_str = "por", "e"
            
        title = "{} {} {}".format(metric_str, by_str, variable_str)
    
        if self.rel_freq:
            metric_str += " (%)"
        
        if self.divide_by is not None:
            divide_by_str = variable_map[self.language][self.divide_by]
            title += " {} {}".format(and_str, divide_by_str)
            
        if self.filters:
            
            filters_text_list = []
            
            if self.polypharmacy:
                filters_text_list.append("Polypharmacy")
            
            filters_text_list += [label_map[key][self.language][str(self.filters[key])]
                                 for key in self.filters
                                 if key in label_map
                                 and str(self.filters[key]) in label_map[key][self.language]]
                
                    
            if "year" in self.filters and len(self.filters["year"]) == 1:
                filters_text_list.append(str(self.filters["year"][0]))
            
            if filters_text_list != []:
                title += " (" + ", ".join(filters_text_list) + ")"
        
        return title
    
    def plot_or_save(self, plt, img_path=None):
        plt.tight_layout()
        plt.draw()
        if img_path is None:
            plt.show()
        else:
            plt.savefig(img_path, bbox_inches="tight")
    
    @abstractmethod
    def plot_graph(self, df, img_path=None):
        pass

class BarPlot(Plot):
    
    def __init__(self, metric, variable, 
                 language="EN", filters=None, divide_by=None, plot_colours=None, 
                 stacked=False, style=None, x_formatter=None, y_formatter=None, 
                 rel_freq=False, rel_freq_labels=False, total=False, polypharmacy=False,
                 bar_format="{:.3f}", kind="bar", average=None, large=False):
        
        super().__init__(language, metric, variable, polypharmacy=polypharmacy,
                 filters=filters, divide_by=divide_by, plot_colours=plot_colours)
        
        self.stacked = stacked
        self.style = style
        self.x_formatter = x_formatter
        self.y_formatter = y_formatter
        self.rel_freq_labels = rel_freq_labels
        self.total = total
        self.bar_format = bar_format
        self.average = average
        self.kind = kind
        self.large = large
        self.fontsize = 14 if large else 18
        
        if self.kind == "barh": 
            # Swap x and y axis for horizontal bar charts
            x_formatter, y_formatter = y_formatter, x_formatter
            self.x_axis_label, self.y_axis_label = self.metric_str, self.variable_str
        else:
            self.x_axis_label, self.y_axis_label = self.variable_str, self.metric_str
        
    
    def plot_graph(self, df, img_path=None):
        
        plt.rcParams["figure.figsize"] = (18, 6) if self.large else (15, 6)
        plt.rcParams["font.size"] = self.fontsize
        
        labels = df.columns.tolist()
        
        if self.plot_colours is not None: # For custom colours
            plot_colours = [self.plot_colours[label] if label in self.plot_colours else "#2E88B6" for label in labels]
        else: # Default colours
            plot_colours = [f"C{i}" for i in range(len(labels))]
        
        axes = df.plot(kind=self.kind, title=self.title, rot=0, 
                       style=self.style, stacked=self.stacked, color=plot_colours)
        
        if len(labels) > 1:
            axes.legend(bbox_to_anchor=(1, 0.5), loc="center left", frameon=False)
        else: # No legend needed if there is only one label
            axes.get_legend().remove()
        
        x_axis, y_axis = axes.get_xaxis(), axes.get_yaxis()
        x_axis.set_label_text(self.x_axis_label)
        y_axis.set_label_text(self.y_axis_label)
        
        if self.kind == "bar":
            y_axis.get_major_formatter().set_scientific(False)
            if len(df.index) > 10: # Rotate x-axis labels to make them fit
                plt.setp(axes.get_xticklabels(), rotation=45, ha="right")
            if self.average is not None:
                plt.text(17.4, self.average * 1.03, f"National average: {self.average.round(4)}", color="orange", fontweight="demibold", horizontalalignment="right")
                axes.axhline(self.average, linestyle="--", color="orange")
        else:
            x_axis.get_major_formatter().set_scientific(False)
            axes.invert_yaxis() # Otherwise the order of the bars is reversed
            if self.average is not None:
                # TODO: Add text
                axes.axvline(self.average, linestyle="--", color="orange")
        
        #if x_formatter:
        #    x_axis.set_major_formatter(x_formatter)
        #if y_formatter:
        #    y_axis.set_major_formatter(y_formatter)
        
        df_total = df.sum(axis=1)
        
        if self.rel_freq_labels:
            
            df_rel = df.div(df_total, axis=0) * 100 if self.rel_freq else df

            # Iterate through the containers
            for c in axes.containers:
                # Get the current segment label (a string); corresponds to column / legend
                label = eval(c.get_label())
                # Create custom labels with percent
                labels = df_rel[label].round(2).astype(str) + "%"
                # Add the annotation
                axes.bar_label(c, labels=labels, label_type="center", 
                               rotation=0, 
                               fontsize=self.fontsize)
        
        if self.total:
            axes.set_ylim(0, max(df_total) * 1.1)
            dummy_bars = axes.bar(df.index, df_total, alpha=0)  # create a "dummy" bar with total height
            axes.bar_label(dummy_bars, rotation=0, fontsize=self.fontsize, fmt=self.bar_format)
            #axes.bar_label(axes.containers[-1], rotation=0, fontsize=self.fontsize, fmt=self.bar_format)
        
        self.plot_or_save(plt, img_path=img_path)

class PiePlot(Plot):
    
    def __init__(self, language, metric, variable, plot_colours=None):
        super().__init__(language, metric, variable, plot_colours=plot_colours)

    def plot_graph(self, outer_df, inner_df):
        # Plotting the nested pie chart
        fig, ax = plt.subplots()
        plt.title(self.title)
        
        # Calculating sizes and labels for the inner and outer pie charts
        outer_sizes = []
        outer_labels = []
        inner_sizes = inner_df[self.metric].tolist()
        inner_labels = inner_df.index.tolist()

        for label in inner_labels:
            outer_sizes.extend(outer_df.loc[label][self.metric].tolist())
            outer_labels.extend(outer_df.loc[label].index.tolist())
            
        #patches, labels, pct_texts = ax.pie(outer_sizes, radius=1, pctdistance=0.75, rotatelabels=True, labels=outer_labels, autopct='%1.1f%%', colors=[self.plot_colours[label] for label, _ in outer_df.index], wedgeprops=dict(width=0.5, edgecolor='w'))
        #for label, pct_text in zip(labels, pct_texts):
        #    pct_text.set_rotation(label.get_rotation())
        
        _, labels = ax.pie(outer_sizes, radius=1, labeldistance=0.75, 
                           rotatelabels=True, labels=outer_labels, 
                           colors=[self.plot_colours[label] for label, _ in outer_df.index],
                           wedgeprops=dict(width=0.5, edgecolor='w'))
        
        for label in labels:
            label.set_horizontalalignment("center")
            label.set_verticalalignment("center")
            
        #patches, labels, pct_texts = ax.pie(inner_sizes, radius=0.5, labeldistance=0.25, pctdistance=0.55, labels=inner_labels, autopct='%1.1f%%', colors=[self.plot_colours[label] for label in inner_labels], wedgeprops=dict(width=0.5, edgecolor='w'))
        
        _, labels = ax.pie(inner_sizes, radius=0.5, labeldistance=0.5, 
                           labels=inner_labels, colors=[self.plot_colours[label] for label in inner_labels], 
                           wedgeprops=dict(width=0.5, edgecolor='w'))
        
        for label in labels:
            label.set_horizontalalignment("center")
            label.set_verticalalignment("center")
        
        # Equal aspect ratio ensures that pie is drawn as a circle
        ax.axis("equal")  
        self.plot_or_save(plt)
        
class Regressor():
    
    def __init__(self, x, y):
        # y = ax + b
        self.x, self.y = x, y
        self.reg = linregress(x, y, alternative="two-sided")
        self.n_decimals = 4
        
    def get_slope(self):
        return round(self.reg.slope, self.n_decimals)

    def get_intercept(self):
        return round(self.reg.intercept, self.n_decimals)
        
    def get_slope_p_value(self):
        return round(self.reg.pvalue, self.n_decimals)
        
    def get_slope_confidence_interval(self, fraction):
        side = abs(t.ppf((1 - fraction) / 2, len(self.x) - 2)) * self.reg.stderr
        return [round(self.get_slope() - side, self.n_decimals),
                round(self.get_slope() + side, self.n_decimals)]
    
    def get_r_squared(self):
        return round(self.reg.rvalue ** 2, self.n_decimals)
    
class Graph(Plot):

    def __init__(self, metric, variable, language="EN", filters=None, top_n=None):
        
        super().__init__(language, metric, variable, rel_freq=False, filters=filters)
        self.top_n = top_n
        self.fontsize = 8
        
    def plot_graph(self, df, img_path=None):
        
        def create_or_add(dict, k, v):
            try:
                dict[k] += v
            except KeyError:
                dict[k] = v
                
        plt.title(self.title)
        
        # Dictionary to keep track of the number of connections (edges) between nodes
        node_sizes = dict()
        edge_weights = dict()
        
        # Process each list to add nodes and edges
        for _, row in df.iterrows():
            k, v = row[self.variable].split(","), row[self.metric]
            for i in range(len(k)):
                node1 = drug_map[self.language][k[i]] if k[i] in drug_map[self.language] else k[i]
                create_or_add(node_sizes, node1, v)
                for j in range(i + 1, len(k)):
                    node2 = drug_map[self.language][k[j]] if k[j] in drug_map[self.language] else k[j]
                    if node2 < node1:
                        node1, node2 = node2, node1
                    create_or_add(edge_weights, (node1, node2), v)
        
        for k, v in node_sizes.items():
            print(f"{k},{v}")
        print()
        return
        # Get the top_n strongest edges
        sorted_edges = sorted(edge_weights.items(), key=lambda x: x[1], reverse=True)
        max_edge = sorted_edges[0][1]
        
        if self.top_n is not None:
            sorted_edges = sorted_edges[:self.top_n]
        
        # Initialize the graph
        G = nx.Graph()
        for (node1, node2), weight in sorted_edges:
            G.add_edge(node1, node2, weight=weight)
        
        
        node_sizes = [node_sizes[node] for node in G.nodes()]
        max_node = max(node_sizes)
        node_sizes = [400 * x / max_node for x in node_sizes]
        
        # Create a list of edge widths (based on shared lists)
        edge_widths = [5 * (G[u][v]['weight'] / max_edge)**2 for u, v in G.edges()]
        
        # Assign a unique color to each node
        node_colors = [plt.cm.tab20(i / len(G.nodes())) for i in range(len(G.nodes()))]
        
        # Draw the graph
        pos = nx.circular_layout(G)
        nx.draw(G, pos, with_labels=True, node_size=node_sizes, width=edge_widths, node_color=node_colors, edge_color="gray")
        
        # Draw edge labels
        print(self.title)
        for u, v in G.edges():
            print((u, v), G[u][v]['weight'])
        print("_" * 80 + "\n")
            
        self.plot_or_save(plt, img_path=img_path)