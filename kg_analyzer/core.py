#!/usr/bin/env python3
"""
Core module for the Knowledge Graph Analyzer
Provides base functionality for loading and accessing the knowledge graph
"""

import json
from typing import Dict, List, Any, Optional, Union

class KnowledgeGraph:
    """Core class for working with the Python code knowledge graph"""
    
    def __init__(self, filepath: str):
        """
        Initialize the knowledge graph from a JSON file
        
        Args:
            filepath: Path to the knowledge graph JSON file
        """
        self.filepath = filepath
        self.knowledge_graph = self._load_graph()
        self.nodes = self.knowledge_graph['graph']['nodes']
        self.edges = self.knowledge_graph['graph']['links']
        self.metadata = self.knowledge_graph['metadata']
    
    def _load_graph(self) -> Dict[str, Any]:
        """
        Load the knowledge graph from the JSON file
        
        Returns:
            Dict containing the complete knowledge graph
        """
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            raise Exception(f"Error loading knowledge graph from {self.filepath}: {str(e)}")
    
    def get_node_by_id(self, node_id: str) -> Optional[Dict[str, Any]]:
        """
        Find a node by its ID
        
        Args:
            node_id: The ID of the node to find
            
        Returns:
            The node dict if found, None otherwise
        """
        return next((node for node in self.nodes if node['id'] == node_id), None)
    
    def find_nodes(self, **kwargs) -> List[Dict[str, Any]]:
        """
        Find nodes that match the given criteria
        
        Args:
            **kwargs: Key-value pairs to match against node attributes
            
        Returns:
            List of matching nodes
        """
        results = []
        for node in self.nodes:
            match = True
            for key, value in kwargs.items():
                if key not in node or node[key] != value:
                    match = False
                    break
            if match:
                results.append(node)
        return results
    
    def find_edges(self, **kwargs) -> List[Dict[str, Any]]:
        """
        Find edges that match the given criteria
        
        Args:
            **kwargs: Key-value pairs to match against edge attributes
            
        Returns:
            List of matching edges
        """
        results = []
        for edge in self.edges:
            match = True
            for key, value in kwargs.items():
                if key not in edge or edge[key] != value:
                    match = False
                    break
            if match:
                results.append(edge)
        return results
    
    def get_connected_nodes(self, node_id: str, relation: Optional[str] = None, 
                           direction: str = 'outgoing') -> List[Dict[str, Any]]:
        """
        Get nodes connected to the given node
        
        Args:
            node_id: ID of the node to find connections for
            relation: Optional relation type to filter by
            direction: 'outgoing', 'incoming', or 'both'
            
        Returns:
            List of connected nodes
        """
        connected_nodes = []
        
        # Find outgoing connections (source -> target)
        if direction in ['outgoing', 'both']:
            for edge in self.edges:
                if edge['source'] == node_id:
                    if relation is None or edge['relation'] == relation:
                        target_node = self.get_node_by_id(edge['target'])
                        if target_node:
                            connected_nodes.append({
                                'node': target_node,
                                'relation': edge['relation'],
                                'direction': 'outgoing'
                            })
        
        # Find incoming connections (target <- source)
        if direction in ['incoming', 'both']:
            for edge in self.edges:
                if edge['target'] == node_id:
                    if relation is None or edge['relation'] == relation:
                        source_node = self.get_node_by_id(edge['source'])
                        if source_node:
                            connected_nodes.append({
                                'node': source_node,
                                'relation': edge['relation'],
                                'direction': 'incoming'
                            })
        
        return connected_nodes
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the analyzed codebase
        
        Returns:
            Dict containing statistics
        """
        return self.metadata.get('stats', {})
    
    def get_build_info(self) -> Dict[str, Any]:
        """
        Get build information about the analyzed codebase
        
        Returns:
            Dict containing build information
        """
        return self.metadata.get('build_info', {})
