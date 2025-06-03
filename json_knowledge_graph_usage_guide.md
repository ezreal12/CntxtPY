# Python Code Knowledge Graph Usage Guide

## Introduction

This guide provides detailed instructions for working with the `python_code_knowledge_graph.json` file, which represents a comprehensive knowledge graph of a Python codebase. The knowledge graph captures code structure, relationships, and metadata in a JSON format that can be used for various code analysis tasks.

## File Structure Overview

The JSON file contains two main sections:

1. **Graph Structure** (`graph` key):
   - `directed`: Boolean indicating if the graph is directed (true)
   - `multigraph`: Boolean indicating if multiple edges are allowed between nodes (false)
   - `nodes`: Array of node objects representing code elements
   - `edges`: Array of edge objects representing relationships between nodes

2. **Metadata** (`metadata` key):
   - `stats`: Statistics about the analyzed codebase
   - `build_info`: Python version and build tools
   - `documentation`: Documentation paths
   - `analysis_timestamp`: When the analysis was performed
   - `analyzed_directory`: Root directory of the analyzed code
   - `dependencies`: Project dependencies

## Node Types

The knowledge graph includes these node types:

- `file`: Source code files
- `function`: Function definitions
- `class`: Class definitions
- `variable`: Variable declarations
- `import`: Import statements
- `comment`: Code comments

## Relationship Types

Key relationships between nodes include:

- `DEFINES`: Connects a file to functions/classes it defines
- `HAS_FUNCTION`: Connects a class to its methods
- `HAS_VARIABLE`: Connects a file or class to variables it contains
- `IMPORTS`: Connects a file to packages/modules it imports
- `HAS_COMMENT`: Connects a file to its comments
- `CALLS`: Connects a function to functions it calls
- `REFERENCES`: Connects elements to elements they reference

## Practical Usage Examples

### 1. Finding Class and Function Relationships

To find connections between classes and their methods:

```python
import json

# Load the knowledge graph
with open('python_code_knowledge_graph.json', 'r') as f:
    knowledge_graph = json.load(f)

# Find all classes
classes = [node for node in knowledge_graph['graph']['nodes'] if node.get('type') == 'class']

# For each class, find its methods
for class_node in classes:
    class_id = class_node['id']
    class_methods = []
    
    # Find edges that connect the class to its methods
    for edge in knowledge_graph['graph']['edges']:
        if edge['source'] == class_id and edge['relation'] == 'HAS_FUNCTION':
            target_id = edge['target']
            # Find the method node
            method = next((node for node in knowledge_graph['graph']['nodes'] 
                          if node['id'] == target_id), None)
            if method:
                class_methods.append(method)
    
    print(f"Class: {class_node.get('name')}")
    print(f"Methods: {[method.get('name') for method in class_methods]}")
    print()
```

### 2. Tracing Function Parameters and Return Types

To analyze a function's parameters and return type:

```python
def find_function_details(function_name):
    # Find the function node
    function_node = next((node for node in knowledge_graph['graph']['nodes'] 
                         if node.get('type') == 'function' and node.get('name') == function_name), None)
    
    if not function_node:
        print(f"Function '{function_name}' not found")
        return
    
    print(f"Function: {function_name}")
    print(f"Return type: {function_node.get('return_type')}")
    print("Parameters:")
    
    for param in function_node.get('parameters', []):
        param_name = param.get('name')
        param_type = param.get('type') or 'Not specified'
        default_value = param.get('default') or 'None'
        print(f"  - {param_name} (Type: {param_type}, Default: {default_value})")
```

### 3. Finding Issues in Code by Line Number

If an error occurs at a specific line in a file, you can find related code elements:

```python
def find_elements_at_line(file_path, line_number):
    # Find the file node
    file_node = next((node for node in knowledge_graph['graph']['nodes']
                     if node.get('type') == 'file' and node.get('path') == file_path), None)
    
    if not file_node:
        print(f"File '{file_path}' not found")
        return
    
    file_id = file_node['id']
    elements = []
    
    # Find all nodes related to this file
    for edge in knowledge_graph['graph']['edges']:
        if edge['source'] == file_id:
            target_id = edge['target']
            target_node = next((node for node in knowledge_graph['graph']['nodes'] 
                               if node['id'] == target_id), None)
            if target_node:
                # Check if the node has line_number attribute
                if 'line_number' in target_node and target_node['line_number'] == line_number:
                    elements.append(target_node)
                # Check function definitions that might contain this line
                elif target_node.get('type') == 'function':
                    # Get the function's line range if available
                    start_line = target_node.get('start_line')
                    end_line = target_node.get('end_line')
                    if start_line and end_line and start_line <= line_number <= end_line:
                        elements.append(target_node)
    
    return elements
```

### 4. Analyzing Code Dependencies

To analyze dependencies between files:

```python
def analyze_file_dependencies(file_path):
    # Find the file node
    file_node = next((node for node in knowledge_graph['graph']['nodes']
                     if node.get('type') == 'file' and node.get('path') == file_path), None)
    
    if not file_node:
        print(f"File '{file_path}' not found")
        return
    
    file_id = file_node['id']
    imports = []
    
    # Find all imports in this file
    for edge in knowledge_graph['graph']['edges']:
        if edge['source'] == file_id and edge['relation'] == 'IMPORTS':
            target_id = edge['target']
            import_node = next((node for node in knowledge_graph['graph']['nodes'] 
                               if node['id'] == target_id), None)
            if import_node:
                imports.append(import_node.get('name'))
    
    print(f"File '{file_path}' imports:")
    for imp in imports:
        print(f"  - {imp}")
    
    # Find files that import this file
    imported_by = []
    file_name = file_path.split('/')[-1]
    
    for edge in knowledge_graph['graph']['edges']:
        if edge['relation'] == 'IMPORTS':
            target_id = edge['target']
            target_node = next((node for node in knowledge_graph['graph']['nodes'] 
                               if node['id'] == target_id), None)
            
            # Check if the imported module matches this file
            if target_node and target_node.get('name') == file_name.replace('.py', ''):
                source_node = next((node for node in knowledge_graph['graph']['nodes'] 
                                   if node['id'] == edge['source']), None)
                if source_node and source_node.get('type') == 'file':
                    imported_by.append(source_node.get('path'))
    
    print(f"File '{file_path}' is imported by:")
    for imp in imported_by:
        print(f"  - {imp}")
```

### 5. Finding Function Call Chains

To trace function call chains (which functions call which other functions):

```python
def trace_function_calls(function_name, max_depth=3):
    def find_function_node(name):
        return next((node for node in knowledge_graph['graph']['nodes']
                    if node.get('type') == 'function' and node.get('name') == name), None)
    
    def trace_calls(func_node, current_depth=0, visited=None):
        if visited is None:
            visited = set()
        
        if not func_node or current_depth >= max_depth or func_node['id'] in visited:
            return
        
        visited.add(func_node['id'])
        func_id = func_node['id']
        calls = []
        
        # Find all functions called by this function
        for edge in knowledge_graph['graph']['edges']:
            if edge['source'] == func_id and edge['relation'] == 'CALLS':
                target_id = edge['target']
                called_func = next((node for node in knowledge_graph['graph']['nodes'] 
                                   if node['id'] == target_id), None)
                if called_func:
                    calls.append(called_func)
                    print(f"{'  ' * (current_depth+1)}→ {called_func.get('name')}")
                    trace_calls(called_func, current_depth + 1, visited)
    
    # Find the starting function
    start_func = find_function_node(function_name)
    if not start_func:
        print(f"Function '{function_name}' not found")
        return
    
    print(f"Call chain starting from '{function_name}':")
    trace_calls(start_func)
```

## Advanced Usage Scenarios

### Generating Visual Representations

You can convert the JSON knowledge graph to visual formats:

```python
import networkx as nx
import matplotlib.pyplot as plt

def visualize_knowledge_graph(focus_type=None):
    # Create a NetworkX graph
    G = nx.DiGraph()
    
    # Add nodes
    for node in knowledge_graph['graph']['nodes']:
        # Filter by type if specified
        if focus_type and node.get('type') != focus_type:
            continue
        G.add_node(node['id'], **node)
    
    # Add edges
    for edge in knowledge_graph['graph']['edges']:
        source = edge['source']
        target = edge['target']
        # Only add edges if both nodes exist in the graph
        if source in G.nodes and target in G.nodes:
            G.add_edge(source, target, relation=edge['relation'])
    
    # Draw the graph
    plt.figure(figsize=(15, 10))
    pos = nx.spring_layout(G)
    nx.draw_networkx(G, pos, with_labels=True, node_size=500, 
                    font_size=10, node_color='lightblue')
    plt.title(f"Code Knowledge Graph {f'({focus_type})' if focus_type else ''}")
    plt.axis('off')
    plt.show()
```

### Searching for Code Patterns

You can search for specific patterns in the code:

```python
def find_pattern(pattern_type, search_term):
    """
    Search for patterns like:
    - pattern_type='variable-usage': Find where a variable is used
    - pattern_type='error-prone': Find potentially problematic patterns
    - pattern_type='function-complexity': Find complex functions
    """
    results = []
    
    if pattern_type == 'variable-usage':
        # Find variable nodes matching the name
        var_nodes = [node for node in knowledge_graph['graph']['nodes']
                    if node.get('type') == 'variable' and search_term in node.get('name', '')]
        
        for var_node in var_nodes:
            var_id = var_node['id']
            # Find references to this variable
            for edge in knowledge_graph['graph']['edges']:
                if edge['target'] == var_id and edge['relation'] == 'REFERENCES':
                    source_id = edge['source']
                    source_node = next((node for node in knowledge_graph['graph']['nodes'] 
                                      if node['id'] == source_id), None)
                    if source_node:
                        results.append({
                            'variable': var_node.get('name'),
                            'referenced_by': source_node.get('name'),
                            'referenced_by_type': source_node.get('type')
                        })
    
    elif pattern_type == 'error-prone':
        # Example: Find functions with many parameters (potentially error-prone)
        func_nodes = [node for node in knowledge_graph['graph']['nodes']
                     if node.get('type') == 'function']
        
        for func_node in func_nodes:
            params = func_node.get('parameters', [])
            if len(params) >= int(search_term):
                results.append({
                    'function': func_node.get('name'),
                    'parameter_count': len(params),
                    'parameters': [param.get('name') for param in params]
                })
    
    return results
```

## Best Practices

1. **Use a JSON Parser**: Always use proper JSON parsing libraries rather than string operations
2. **Cache Results**: Cache results when running intensive queries on large graphs
3. **Filter First**: Filter nodes by type before performing relationship analysis
4. **Combine with Static Analysis**: Use the knowledge graph together with static analysis tools
5. **Update Regularly**: Generate new knowledge graphs when code changes significantly

## Troubleshooting

### Common Issues:

1. **Missing Relationships**: If relationships are missing, check that the analysis ran with sufficient permissions
2. **Incomplete Information**: Some dynamic code constructs might not be fully captured
3. **Node ID Formats**: Be aware that node IDs follow patterns like "Function: function_name"

## Conclusion

The Python Code Knowledge Graph JSON provides a comprehensive representation of code structure and relationships. By effectively querying and analyzing this graph, you can gain insights into code organization, dependencies, potential issues, and optimization opportunities. Use the provided examples as starting points for building more advanced code analysis tools tailored to your specific needs.
