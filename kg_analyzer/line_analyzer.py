#!/usr/bin/env python3
"""
Module for analyzing code elements by line number in the knowledge graph
"""

from typing import Dict, List, Any, Optional
from .core import KnowledgeGraph

class LineAnalyzer:
    """Class for finding and analyzing code elements by line number"""
    
    def __init__(self, kg: KnowledgeGraph):
        """
        Initialize with a knowledge graph
        
        Args:
            kg: KnowledgeGraph instance
        """
        self.kg = kg
    
    def find_file_by_path(self, file_path: str) -> Optional[Dict[str, Any]]:
        """
        Find a file node by its path
        
        Args:
            file_path: Path of the file to find
            
        Returns:
            File node if found, None otherwise
        """
        files = self.kg.find_nodes(type='file', path=file_path)
        return files[0] if files else None
    
    def find_elements_at_line(self, file_path: str, line_number: int) -> Dict[str, Any]:
        """
        Find code elements defined at or containing a specific line number
        
        Args:
            file_path: Path of the file to search in
            line_number: Line number to search for
            
        Returns:
            Dict with elements found at the specified line
        """
        file_node = self.find_file_by_path(file_path)
        
        if not file_node:
            return {"error": f"File '{file_path}' not found"}
        
        file_id = file_node['id']
        elements = {
            "exact_match": [],  # Elements defined exactly at this line
            "containing": []    # Functions/classes containing this line
        }
        
        # Find elements connected to this file
        connections = self.kg.get_connected_nodes(file_id, direction='outgoing')
        
        for conn in connections:
            node = conn['node']
            
            # Check for exact line number match
            if 'line_number' in node and node['line_number'] == line_number:
                elements["exact_match"].append(node)
            
            # Check for functions containing this line
            elif node.get('type') in ['function', 'class']:
                start_line = node.get('start_line')
                end_line = node.get('end_line')
                
                if start_line is not None and end_line is not None:
                    if start_line <= line_number <= end_line:
                        elements["containing"].append(node)
        
        return elements
    
    def find_nodes_by_line_range(self, file_path: str, start_line: int, end_line: int) -> Dict[str, Any]:
        """
        Find code elements within a line range
        
        Args:
            file_path: Path of the file to search in
            start_line: Start line number (inclusive)
            end_line: End line number (inclusive)
            
        Returns:
            Dict with elements found within the specified line range
        """
        file_node = self.find_file_by_path(file_path)
        
        if not file_node:
            return {"error": f"File '{file_path}' not found"}
        
        file_id = file_node['id']
        elements = []
        
        # Find elements connected to this file
        connections = self.kg.get_connected_nodes(file_id, direction='outgoing')
        
        for conn in connections:
            node = conn['node']
            
            # Case 1: Node has line_number attribute
            if 'line_number' in node and start_line <= node['line_number'] <= end_line:
                elements.append(node)
                continue
            
            # Case 2: Node has start_line and end_line attributes
            if 'start_line' in node and 'end_line' in node:
                # Node is fully contained in range
                if start_line <= node['start_line'] and node['end_line'] <= end_line:
                    elements.append(node)
                    continue
                
                # Node overlaps with range
                if (node['start_line'] <= end_line and start_line <= node['end_line']):
                    elements.append(node)
                    continue
        
        return {
            "file": file_node,
            "start_line": start_line,
            "end_line": end_line,
            "elements": elements
        }
    
    def get_function_at_line(self, file_path: str, line_number: int) -> Optional[Dict[str, Any]]:
        """
        Get the function containing a specific line number
        
        Args:
            file_path: Path of the file to search in
            line_number: Line number
            
        Returns:
            Function node if found, None otherwise
        """
        elements = self.find_elements_at_line(file_path, line_number)
        
        if 'error' in elements:
            return None
        
        # First check containing elements
        for node in elements.get('containing', []):
            if node.get('type') == 'function':
                return node
        
        # Then check exact matches
        for node in elements.get('exact_match', []):
            if node.get('type') == 'function':
                return node
        
        return None
