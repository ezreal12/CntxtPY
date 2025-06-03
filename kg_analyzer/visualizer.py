#!/usr/bin/env python3
"""
Module for visualizing the knowledge graph
"""

import networkx as nx
import matplotlib.pyplot as plt
from typing import Dict, List, Any, Optional
from .core import KnowledgeGraph

class KnowledgeGraphVisualizer:
    """Class for visualizing the knowledge graph"""
    
    def __init__(self, kg: KnowledgeGraph):
        """
        Initialize with a knowledge graph
        
        Args:
            kg: KnowledgeGraph instance
        """
        self.kg = kg
    
    def create_networkx_graph(self, focus_type: Optional[str] = None, 
                             node_limit: int = 100) -> nx.DiGraph:
        """
        Create a NetworkX graph from the knowledge graph
        
        Args:
            focus_type: Optional node type to focus on
            node_limit: Maximum number of nodes to include
            
        Returns:
            NetworkX DiGraph
        """
        G = nx.DiGraph()
        
        # Filter nodes by type if specified
        nodes = self.kg.nodes
        if focus_type:
            nodes = [n for n in nodes if n.get('type') == focus_type]
        
        # Apply limit
        if len(nodes) > node_limit:
            nodes = nodes[:node_limit]
        
        # Add nodes
        for node in nodes:
            # Create a simplified label for display
            if 'name' in node:
                label = f"{node.get('type', '??')}: {node.get('name', '??')}"
            else:
                label = node.get('id', 'Unknown')
                
            # Add additional attributes for visualization
            G.add_node(
                node['id'],
                label=label,
                node_type=node.get('type', 'unknown'),
                **node  # Add all original node attributes
            )
        
        # Add edges between nodes that are in the graph
        for edge in self.kg.edges:
            source = edge['source']
            target = edge['target']
            if source in G.nodes and target in G.nodes:
                G.add_edge(source, target, relation=edge['relation'])
        
        return G
    
    def visualize_graph(self, focus_type: Optional[str] = None, 
                       node_limit: int = 100, 
                       title: str = "Code Knowledge Graph",
                       figsize: tuple = (15, 10),
                       save_path: Optional[str] = None) -> None:
        """
        Visualize the knowledge graph
        
        Args:
            focus_type: Optional node type to focus on
            node_limit: Maximum number of nodes to include
            title: Title for the visualization
            figsize: Figure size as (width, height)
            save_path: Optional path to save the visualization to
        """
        G = self.create_networkx_graph(focus_type, node_limit)
        
        if not G.nodes:
            print("No nodes to visualize")
            return
            
        plt.figure(figsize=figsize)
        
        # Set node colors based on type
        node_colors = []
        for node in G.nodes:
            node_type = G.nodes[node].get('node_type', 'unknown')
            if node_type == 'file':
                node_colors.append('lightblue')
            elif node_type == 'function':
                node_colors.append('lightgreen')
            elif node_type == 'class':
                node_colors.append('lightcoral')
            elif node_type == 'variable':
                node_colors.append('yellow')
            else:
                node_colors.append('lightgray')
        
        # Create layout
        pos = nx.spring_layout(G, k=0.8)
        
        # Draw nodes
        nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=500, alpha=0.8)
        
        # Draw edges
        nx.draw_networkx_edges(G, pos, width=1, alpha=0.5, arrows=True, arrowstyle='->')
        
        # Draw labels
        labels = {node: G.nodes[node].get('label', node) for node in G.nodes}
        nx.draw_networkx_labels(G, pos, labels=labels, font_size=8)
        
        # Set title
        subtitle = f" ({focus_type})" if focus_type else ""
        plt.title(f"{title}{subtitle}")
        
        plt.axis('off')
        
        if save_path:
            plt.savefig(save_path, bbox_inches='tight')
            print(f"Visualization saved to {save_path}")
        else:
            plt.show()
    
    def visualize_call_graph(self, function_name: str, max_depth: int = 2,
                           title: str = "Function Call Graph",
                           figsize: tuple = (12, 8),
                           save_path: Optional[str] = None) -> None:
        """
        Visualize a function call graph
        
        Args:
            function_name: Name of the function to start from
            max_depth: Maximum depth to trace
            title: Title for the visualization
            figsize: Figure size as (width, height)
            save_path: Optional path to save the visualization to
        """
        # First find the function
        functions = self.kg.find_nodes(type='function', name=function_name)
        if not functions:
            print(f"Function '{function_name}' not found")
            return
        
        start_func = functions[0]
        
        # Create a new graph for the call hierarchy
        G = nx.DiGraph()
        G.add_node(start_func['id'], **start_func)
        
        # Helper function to recursively add call relationships
        def add_calls(func_id, current_depth=0, visited=None):
            if visited is None:
                visited = set()
                
            if func_id in visited or current_depth >= max_depth:
                return
                
            visited.add(func_id)
            
            # Find functions called by this function
            for edge in self.kg.find_edges(source=func_id, relation='CALLS'):
                target_id = edge['target']
                called_func = self.kg.get_node_by_id(target_id)
                
                if called_func:
                    G.add_node(target_id, **called_func)
                    G.add_edge(func_id, target_id, relation='CALLS')
                    add_calls(target_id, current_depth + 1, visited)
        
        # Start adding calls from our function
        add_calls(start_func['id'])
        
        if len(G.nodes) <= 1:
            print(f"No calls found for function '{function_name}'")
            return
        
        plt.figure(figsize=figsize)
        
        # Create layout
        pos = nx.spring_layout(G)
        
        # Draw nodes
        nx.draw_networkx_nodes(G, pos, node_color='lightgreen', node_size=700, alpha=0.8)
        
        # Draw edges
        nx.draw_networkx_edges(G, pos, width=1.5, alpha=0.7, arrows=True, arrowstyle='->')
        
        # Draw labels
        labels = {node: G.nodes[node].get('name', node) for node in G.nodes}
        nx.draw_networkx_labels(G, pos, labels=labels, font_size=10)
        
        plt.title(f"{title}: {function_name}")
        plt.axis('off')
        
        if save_path:
            plt.savefig(save_path, bbox_inches='tight')
            print(f"Call graph visualization saved to {save_path}")
        else:
            plt.show()
    
    def visualize_file_dependencies(self, title: str = "File Dependencies",
                                 figsize: tuple = (14, 10),
                                 save_path: Optional[str] = None) -> None:
        """
        Visualize file dependencies
        
        Args:
            title: Title for the visualization
            figsize: Figure size as (width, height)
            save_path: Optional path to save the visualization to
        """
        # Create a new graph for file dependencies
        G = nx.DiGraph()
        
        # Add nodes for all files
        file_nodes = self.kg.find_nodes(type='file')
        for node in file_nodes:
            G.add_node(node['id'], **node)
        
        # Add edges for imports
        for edge in self.kg.find_edges(relation='IMPORTS'):
            source_id = edge['source']
            target_id = edge['target']
            
            # Check if source is a file
            source_node = self.kg.get_node_by_id(source_id)
            if not source_node or source_node.get('type') != 'file':
                continue
            
            # Check if target is an import
            target_node = self.kg.get_node_by_id(target_id)
            if not target_node or target_node.get('type') != 'import':
                continue
            
            # Find if there's a file corresponding to this import
            import_name = target_node.get('name', '')
            
            # Add the edge
            G.add_node(target_id, **target_node)
            G.add_edge(source_id, target_id, relation='IMPORTS')
        
        if not G.edges:
            print("No file dependencies found to visualize")
            return
        
        plt.figure(figsize=figsize)
        
        # Create layout
        pos = nx.spring_layout(G)
        
        # Draw nodes with different colors for files and imports
        file_nodes = [n for n in G.nodes if self.kg.get_node_by_id(n).get('type') == 'file']
        import_nodes = [n for n in G.nodes if self.kg.get_node_by_id(n).get('type') == 'import']
        
        nx.draw_networkx_nodes(G, pos, nodelist=file_nodes, 
                              node_color='lightblue', node_size=700, alpha=0.8)
        nx.draw_networkx_nodes(G, pos, nodelist=import_nodes, 
                              node_color='lightgreen', node_size=500, alpha=0.8)
        
        # Draw edges
        nx.draw_networkx_edges(G, pos, width=1.2, alpha=0.6, arrows=True)
        
        # Draw labels
        file_labels = {n: self.kg.get_node_by_id(n).get('path', '').split('/')[-1] for n in file_nodes}
        import_labels = {n: self.kg.get_node_by_id(n).get('name', '') for n in import_nodes}
        
        nx.draw_networkx_labels(G, pos, labels={**file_labels, **import_labels}, font_size=8)
        
        plt.title(title)
        plt.axis('off')
        
        if save_path:
            plt.savefig(save_path, bbox_inches='tight')
            print(f"File dependency visualization saved to {save_path}")
        else:
            plt.show()
