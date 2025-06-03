# Python Code Knowledge Graph Usage Guide

## Overview

The `python_code_knowledge_graph.json` file contains a comprehensive representation of a Python codebase's structure, elements, and relationships. This guide explains how to use this file for code analysis, debugging, and understanding complex codebases.

## File Structure

The JSON file contains a graph structure with:

- **nodes**: Array of code elements (files, classes, functions, variables, etc.)
- **links**: Array of relationships between nodes

Each node has:
- `id`: Unique identifier
- `type`: Element type (file, class, function, etc.)
- Additional attributes specific to the element type

## How to Use the Knowledge Graph

### 1. Loading the JSON File

```python
import json

with open('python_code_knowledge_graph.json', 'r') as f:
    knowledge_graph = json.load(f)
    
# Access nodes and links
nodes = knowledge_graph['graph']['nodes']
links = knowledge_graph['graph']['links']
```

### 2. Finding Code Elements

#### Find a specific file:

```python
def find_file(filename):
    return [node for node in nodes if node.get('type') == 'file' and node.get('path') == filename]
```

#### Find all functions in a file:

```python
def find_functions_in_file(file_node_id):
    # Find all function nodes that are linked to this file
    function_nodes = []
    for link in links:
        if link['source'] == file_node_id and link['relation'] == 'CONTAINS':
            # Find the target node
            for node in nodes:
                if node['id'] == link['target'] and node['type'] == 'function':
                    function_nodes.append(node)
    return function_nodes
```

### 3. Analyzing Class Hierarchies

```python
def find_class_methods(class_name):
    # First find the class node
    class_node = next((node for node in nodes if node.get('type') == 'class' and node.get('name') == class_name), None)
    if not class_node:
        return []
        
    # Find all methods of this class
    methods = []
    for link in links:
        if link['source'] == class_node['id'] and link['relation'] == 'HAS_METHOD':
            for node in nodes:
                if node['id'] == link['target']:
                    methods.append(node)
    return methods
```

### 4. Tracing Dependencies

```python
def find_imports(file_node_id):
    imports = []
    for link in links:
        if link['source'] == file_node_id and link['relation'] == 'IMPORTS':
            for node in nodes:
                if node['id'] == link['target']:
                    imports.append(node)
    return imports
```

### 5. Debugging Error Locations

When an error occurs at a specific line in a file:

```python
def find_elements_at_line(file_path, line_number):
    # Find elements that contain line_number in their definition
    relevant_nodes = []
    for node in nodes:
        # Check if node has line_number information
        if 'line_number' in node and node.get('line_number') == line_number:
            # Find which file this node belongs to
            for link in links:
                if link['target'] == node['id'] and link['relation'] == 'CONTAINS':
                    source_node = next((n for n in nodes if n['id'] == link['source']), None)
                    if source_node and source_node.get('path') == file_path:
                        relevant_nodes.append(node)
    return relevant_nodes
```

### 6. Finding Function Parameters and Return Types

```python
def get_function_signature(function_name):
    func_node = next((node for node in nodes if node.get('type') == 'function' and node.get('name') == function_name), None)
    if not func_node:
        return None
        
    return {
        'name': func_node['name'],
        'parameters': func_node.get('parameters', []),
        'return_type': func_node.get('return_type')
    }
```

### 7. Analyzing Code Comments

```python
def find_comments_for_function(function_id):
    comments = []
    for node in nodes:
        if node.get('type') == 'comment' and node.get('associated_element') == function_id:
            comments.append(node)
    return comments
```

## Use Cases

1. **Code Navigation**: Quickly find relevant code sections without manual searching
2. **Dependency Analysis**: Identify module dependencies and import relationships
3. **Refactoring Support**: Analyze impact of changes before implementation
4. **Documentation Generation**: Extract structured information about code components
5. **Error Diagnosis**: Find related code elements when debugging errors
6. **API Understanding**: Extract function signatures and parameter information
7. **Architecture Visualization**: Visualize high-level code structure and relationships

## Advanced Usage: Visualization

You can visualize the knowledge graph using graph visualization libraries:

```python
import networkx as nx
import matplotlib.pyplot as plt
from networkx.readwrite import json_graph

# Create a NetworkX graph from the JSON data
G = json_graph.node_link_graph(knowledge_graph['graph'])

# Create a plot
plt.figure(figsize=(15, 10))
pos = nx.spring_layout(G)
nx.draw(G, pos, with_labels=True, node_size=700, node_color='skyblue', font_size=8)
plt.title('Python Code Knowledge Graph')
plt.show()
```

## Conclusion

The Python Code Knowledge Graph provides a powerful way to navigate and understand complex codebases. By leveraging this structured representation, developers can more effectively explore, debug, and maintain Python projects.
"
