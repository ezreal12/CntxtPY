#!/usr/bin/env python3
"""
Module for analyzing code dependencies in the knowledge graph
"""

from typing import Dict, List, Any, Optional
from .core import KnowledgeGraph

class DependencyAnalyzer:
    """Class for analyzing dependencies between files and code elements"""
    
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
    
    def analyze_file_dependencies(self, file_path: str) -> Dict[str, Any]:
        """
        Analyze dependencies of a file
        
        Args:
            file_path: Path of the file to analyze
            
        Returns:
            Dict with import information
        """
        file_node = self.find_file_by_path(file_path)
        
        if not file_node:
            return {"error": f"File '{file_path}' not found"}
        
        file_id = file_node['id']
        
        # Find all imports in this file
        import_edges = self.kg.find_edges(source=file_id, relation='IMPORTS')
        imports = []
        
        for edge in import_edges:
            target_id = edge['target']
            import_node = self.kg.get_node_by_id(target_id)
            if import_node:
                imports.append(import_node)
        
        # Find files that import this file
        imported_by = []
        file_name = file_path.split('/')[-1]
        file_module = file_name.replace('.py', '')
        
        for node in self.kg.find_nodes(type='import'):
            if node.get('name') == file_module:
                # Find files that have this import
                for edge in self.kg.find_edges(target=node['id'], relation='IMPORTS'):
                    source_id = edge['source']
                    source_node = self.kg.get_node_by_id(source_id)
                    if source_node and source_node.get('type') == 'file':
                        imported_by.append(source_node)
        
        return {
            "file": file_node,
            "imports": imports,
            "imported_by": imported_by
        }
    
    def get_file_dependencies_graph(self, file_path: str = None) -> Dict[str, Any]:
        """
        Get a dependency graph for files
        
        Args:
            file_path: Optional path to start analysis from
            
        Returns:
            Dict with dependency graph information
        """
        files = [self.find_file_by_path(file_path)] if file_path else self.kg.find_nodes(type='file')
        
        if file_path and not files[0]:
            return {"error": f"File '{file_path}' not found"}
        
        dependency_graph = {}
        
        for file_node in files:
            file_path = file_node['path']
            deps = self.analyze_file_dependencies(file_path)
            dependency_graph[file_path] = {
                'imports': [imp.get('name', '') for imp in deps.get('imports', [])],
                'imported_by': [imp.get('path', '') for imp in deps.get('imported_by', [])]
            }
            
        return dependency_graph
