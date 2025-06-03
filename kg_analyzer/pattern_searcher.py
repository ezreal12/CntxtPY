#!/usr/bin/env python3
"""
Module for searching code patterns in the knowledge graph
"""

from typing import Dict, List, Any, Optional
from .core import KnowledgeGraph

class PatternSearcher:
    """Class for finding patterns in the code knowledge graph"""
    
    def __init__(self, kg: KnowledgeGraph):
        """
        Initialize with a knowledge graph
        
        Args:
            kg: KnowledgeGraph instance
        """
        self.kg = kg
    
    def find_variable_usage(self, variable_name: str) -> List[Dict[str, Any]]:
        """
        Find where a variable is used
        
        Args:
            variable_name: Name of the variable to search for
            
        Returns:
            List of locations where the variable is used
        """
        # Find variable nodes matching the name
        var_nodes = self.kg.find_nodes(type='variable', name=variable_name)
        
        if not var_nodes:
            return []
        
        results = []
        
        for var_node in var_nodes:
            var_id = var_node['id']
            
            # Find references to this variable
            for edge in self.kg.find_edges(target=var_id, relation='REFERENCES'):
                source_id = edge['source']
                source_node = self.kg.get_node_by_id(source_id)
                
                if source_node:
                    # Find where this reference is located
                    file_info = self._find_containing_file(source_node['id'])
                    
                    results.append({
                        'variable': var_node,
                        'referenced_by': source_node,
                        'file_info': file_info
                    })
        
        return results
    
    def _find_containing_file(self, node_id: str) -> Dict[str, Any]:
        """
        Find the file containing a node
        
        Args:
            node_id: ID of the node to find the containing file for
            
        Returns:
            Dict with file information
        """
        # Look for incoming DEFINES or HAS_* edges from file nodes
        for edge in self.kg.find_edges(target=node_id):
            source_id = edge['source']
            source_node = self.kg.get_node_by_id(source_id)
            
            if source_node and source_node.get('type') == 'file':
                return {
                    'file': source_node,
                    'relation': edge['relation']
                }
            
            # If the source is not a file, recursively check its container
            if source_node:
                file_info = self._find_containing_file(source_id)
                if file_info.get('file'):
                    return file_info
        
        return {'file': None, 'relation': None}
    
    def find_error_prone_functions(self, param_threshold: int = 5) -> List[Dict[str, Any]]:
        """
        Find potentially error-prone functions based on parameter count
        
        Args:
            param_threshold: Minimum number of parameters to consider error-prone
            
        Returns:
            List of functions with many parameters
        """
        results = []
        
        func_nodes = self.kg.find_nodes(type='function')
        
        for func_node in func_nodes:
            params = func_node.get('parameters', [])
            if len(params) >= param_threshold:
                # Find the containing file
                file_info = self._find_containing_file(func_node['id'])
                
                results.append({
                    'function': func_node,
                    'parameter_count': len(params),
                    'parameters': params,
                    'file_info': file_info
                })
        
        return results
    
    def find_complex_functions(self, complexity_metric: str = 'calls',
                              threshold: int = 5) -> List[Dict[str, Any]]:
        """
        Find complex functions based on different metrics
        
        Args:
            complexity_metric: Metric to use ('calls', 'lines', 'cognitive')
            threshold: Threshold value for the metric
            
        Returns:
            List of complex functions
        """
        results = []
        
        func_nodes = self.kg.find_nodes(type='function')
        
        for func_node in func_nodes:
            complexity = 0
            
            if complexity_metric == 'calls':
                # Count outgoing CALLS edges
                calls = self.kg.find_edges(source=func_node['id'], relation='CALLS')
                complexity = len(calls)
            
            elif complexity_metric == 'lines':
                # Calculate lines of code if start_line and end_line are available
                start_line = func_node.get('start_line')
                end_line = func_node.get('end_line')
                
                if start_line is not None and end_line is not None:
                    complexity = end_line - start_line + 1
                else:
                    continue  # Skip if line information is not available
            
            elif complexity_metric == 'cognitive':
                # This would require additional information in the knowledge graph
                # For now, we'll use a combination of calls and lines as a proxy
                calls = self.kg.find_edges(source=func_node['id'], relation='CALLS')
                start_line = func_node.get('start_line')
                end_line = func_node.get('end_line')
                
                call_count = len(calls)
                line_count = (end_line - start_line + 1) if start_line is not None and end_line is not None else 0
                
                complexity = call_count * 0.5 + line_count * 0.1
            
            if complexity >= threshold:
                # Find the containing file
                file_info = self._find_containing_file(func_node['id'])
                
                results.append({
                    'function': func_node,
                    'complexity': complexity,
                    'metric': complexity_metric,
                    'file_info': file_info
                })
        
        return results
    
    def find_unused_functions(self) -> List[Dict[str, Any]]:
        """
        Find functions that are not called by any other function
        
        Returns:
            List of unused functions
        """
        results = []
        
        func_nodes = self.kg.find_nodes(type='function')
        
        for func_node in func_nodes:
            # Skip if this is likely a method in a class
            if func_node.get('name', '').startswith('__') and func_node.get('name', '').endswith('__'):
                continue
                
            # Check if any function calls this function
            caller_edges = self.kg.find_edges(target=func_node['id'], relation='CALLS')
            
            if not caller_edges:
                # Find the containing file
                file_info = self._find_containing_file(func_node['id'])
                
                results.append({
                    'function': func_node,
                    'file_info': file_info
                })
        
        return results
    
    def find_pattern(self, pattern_type: str, search_term: str) -> List[Dict[str, Any]]:
        """
        Search for patterns in the code
        
        Args:
            pattern_type: Type of pattern to search for
                - 'variable-usage': Find where a variable is used
                - 'error-prone': Find functions with many parameters
                - 'complex': Find complex functions
                - 'unused': Find unused functions
            search_term: Search term or threshold value
            
        Returns:
            List of matching results
        """
        if pattern_type == 'variable-usage':
            return self.find_variable_usage(search_term)
        
        elif pattern_type == 'error-prone':
            try:
                threshold = int(search_term)
                return self.find_error_prone_functions(threshold)
            except ValueError:
                return []
        
        elif pattern_type == 'complex':
            parts = search_term.split(':')
            if len(parts) == 2:
                metric, threshold_str = parts
                try:
                    threshold = int(threshold_str)
                    return self.find_complex_functions(metric, threshold)
                except ValueError:
                    return []
            return []
        
        elif pattern_type == 'unused':
            return self.find_unused_functions()
        
        return []
