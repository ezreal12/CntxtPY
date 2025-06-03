#!/usr/bin/env python3
"""
Module for analyzing function call chains in the knowledge graph
"""

from typing import Dict, List, Any, Optional, Set
from .core import KnowledgeGraph

class CallChainAnalyzer:
    """Class for analyzing function call chains"""
    
    def __init__(self, kg: KnowledgeGraph):
        """
        Initialize with a knowledge graph
        
        Args:
            kg: KnowledgeGraph instance
        """
        self.kg = kg
    
    def find_function_node(self, function_name: str) -> Optional[Dict[str, Any]]:
        """
        Find a function node by name
        
        Args:
            function_name: Name of the function to find
            
        Returns:
            Function node if found, None otherwise
        """
        functions = self.kg.find_nodes(type='function', name=function_name)
        return functions[0] if functions else None
    
    def trace_function_calls(self, function_name: str, max_depth: int = 3) -> Dict[str, Any]:
        """
        Trace the call chain starting from a function
        
        Args:
            function_name: Name of the function to start from
            max_depth: Maximum depth to trace
            
        Returns:
            Dict with call chain information
        """
        start_func = self.find_function_node(function_name)
        
        if not start_func:
            return {"error": f"Function '{function_name}' not found"}
        
        call_chain = {
            "function": start_func,
            "calls": [],
            "depth": 0
        }
        
        visited = set()
        self._trace_calls_recursive(start_func, call_chain, visited, 0, max_depth)
        
        return call_chain
    
    def _trace_calls_recursive(self, func_node: Dict[str, Any], call_info: Dict[str, Any], 
                              visited: Set[str], current_depth: int, max_depth: int) -> None:
        """
        Recursively trace function calls
        
        Args:
            func_node: Function node to trace calls from
            call_info: Dict to store call information
            visited: Set of visited function IDs
            current_depth: Current depth in the call chain
            max_depth: Maximum depth to trace
        """
        if not func_node or current_depth >= max_depth or func_node['id'] in visited:
            return
        
        visited.add(func_node['id'])
        func_id = func_node['id']
        
        # Find all functions called by this function
        for edge in self.kg.find_edges(source=func_id, relation='CALLS'):
            target_id = edge['target']
            called_func = self.kg.get_node_by_id(target_id)
            
            if called_func:
                called_info = {
                    "function": called_func,
                    "calls": [],
                    "depth": current_depth + 1
                }
                call_info["calls"].append(called_info)
                
                # Recurse
                self._trace_calls_recursive(called_func, called_info, visited, 
                                          current_depth + 1, max_depth)
    
    def find_functions_calling(self, function_name: str) -> List[Dict[str, Any]]:
        """
        Find functions that call the specified function
        
        Args:
            function_name: Name of the function to find callers for
            
        Returns:
            List of functions that call the specified function
        """
        func_node = self.find_function_node(function_name)
        
        if not func_node:
            return []
        
        # Find edges where this function is the target of a CALLS relation
        caller_edges = self.kg.find_edges(target=func_node['id'], relation='CALLS')
        callers = []
        
        for edge in caller_edges:
            source_id = edge['source']
            caller = self.kg.get_node_by_id(source_id)
            if caller:
                callers.append(caller)
        
        return callers
    
    def format_call_chain(self, call_chain: Dict[str, Any], include_details: bool = False) -> List[str]:
        """
        Format a call chain for display
        
        Args:
            call_chain: Call chain dict from trace_function_calls
            include_details: Whether to include function details
            
        Returns:
            List of formatted strings representing the call chain
        """
        result = []
        
        def format_node(node, depth):
            indent = "  " * depth
            name = node['function'].get('name', 'unknown')
            line = f"{indent}→ {name}"
            
            if include_details:
                # Add parameter info if available
                params = node['function'].get('parameters', [])
                param_str = ", ".join([p.get('name', '') for p in params])
                line += f" ({param_str})"
            
            result.append(line)
            
            # Process child calls
            for call in node['calls']:
                format_node(call, depth + 1)
        
        # Start with the root function
        name = call_chain['function'].get('name', 'unknown')
        result.append(f"Call chain starting from '{name}':")
        
        # Process child calls
        for call in call_chain['calls']:
            format_node(call, 1)
        
        return result
