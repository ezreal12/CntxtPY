#!/usr/bin/env python3
"""
Module for analyzing class and function relationships in the knowledge graph
"""

from typing import Dict, List, Any, Optional
from .core import KnowledgeGraph

class ClassFunctionAnalyzer:
    """Class for analyzing relationships between classes and functions"""
    
    def __init__(self, kg: KnowledgeGraph):
        """
        Initialize with a knowledge graph
        
        Args:
            kg: KnowledgeGraph instance
        """
        self.kg = kg
    
    def find_all_classes(self) -> List[Dict[str, Any]]:
        """
        Find all classes in the knowledge graph
        
        Returns:
            List of class nodes
        """
        return self.kg.find_nodes(type='class')
    
    def find_class_methods(self, class_name: Optional[str] = None, class_id: Optional[str] = None) -> Dict[str, List[Dict[str, Any]]]:
        """
        Find methods belonging to a class
        
        Args:
            class_name: Name of the class to find methods for
            class_id: ID of the class to find methods for
            
        Returns:
            Dict with class info and list of method nodes
        """
        if class_id is None and class_name is None:
            raise ValueError("Either class_name or class_id must be provided")
        
        if class_id is None:
            # Find class by name
            classes = self.kg.find_nodes(type='class', name=class_name)
            if not classes:
                return {"error": f"Class '{class_name}' not found"}
            class_node = classes[0]
            class_id = class_node['id']
        else:
            class_node = self.kg.get_node_by_id(class_id)
            if not class_node:
                return {"error": f"Class with ID '{class_id}' not found"}
        
        # Find methods
        method_connections = self.kg.get_connected_nodes(
            class_id, relation='HAS_FUNCTION', direction='outgoing'
        )
        
        methods = [conn['node'] for conn in method_connections]
        
        return {
            "class": class_node,
            "methods": methods
        }
    
    def find_function_by_name(self, function_name: str) -> List[Dict[str, Any]]:
        """
        Find functions by name
        
        Args:
            function_name: Name of the function to find
            
        Returns:
            List of matching function nodes
        """
        return self.kg.find_nodes(type='function', name=function_name)
    
    def get_function_details(self, function_name: str) -> Dict[str, Any]:
        """
        Get detailed information about a function
        
        Args:
            function_name: Name of the function
            
        Returns:
            Dict with function details
        """
        functions = self.find_function_by_name(function_name)
        
        if not functions:
            return {"error": f"Function '{function_name}' not found"}
        
        function_node = functions[0]
        
        # Get parameters and return type info
        parameters = function_node.get('parameters', [])
        return_type = function_node.get('return_type')
        
        # Get decorators if available
        decorators = function_node.get('decorators', [])
        
        return {
            "function": function_node,
            "name": function_node.get('name'),
            "return_type": return_type,
            "parameters": parameters,
            "decorators": decorators
        }
    
    def find_all_functions(self) -> List[Dict[str, Any]]:
        """
        Find all functions in the knowledge graph
        
        Returns:
            List of function nodes
        """
        return self.kg.find_nodes(type='function')
