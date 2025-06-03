#!/usr/bin/env python3
"""
Main script to demonstrate the knowledge graph analyzer functionality
"""

import os
import json
import argparse
from kg_analyzer import (
    KnowledgeGraph, 
    ClassFunctionAnalyzer,
    DependencyAnalyzer,
    CallChainAnalyzer,
    LineAnalyzer,
    KnowledgeGraphVisualizer,
    PatternSearcher
)

def print_section(title, underline_char='='):
    """Print a section title with underline"""
    print(f"\n{title}")
    print(underline_char * len(title))

def main():
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Python Code Knowledge Graph Analyzer')
    parser.add_argument('--graph-file', type=str, 
                        default='compression/python_code_knowledge_graph.json',
                        help='Path to the knowledge graph JSON file')
    parser.add_argument('--test', type=str, default='all',
                        help='Test to run (all, stats, classes, functions, dependencies, calls, lines, patterns)')
    
    args = parser.parse_args()
    
    # Check if file exists
    if not os.path.exists(args.graph_file):
        print(f"Error: Knowledge graph file not found at {args.graph_file}")
        return
    
    # Load the knowledge graph
    print(f"Loading knowledge graph from {args.graph_file}...")
    kg = KnowledgeGraph(args.graph_file)
    
    print("Knowledge graph loaded successfully!")
    
    # Initialize analyzers
    class_analyzer = ClassFunctionAnalyzer(kg)
    dep_analyzer = DependencyAnalyzer(kg)
    call_analyzer = CallChainAnalyzer(kg)
    line_analyzer = LineAnalyzer(kg)
    visualizer = KnowledgeGraphVisualizer(kg)
    pattern_searcher = PatternSearcher(kg)
    
    # Run tests based on user's choice
    if args.test in ['all', 'stats']:
        run_stats_test(kg)
    
    if args.test in ['all', 'classes']:
        run_class_test(class_analyzer)
    
    if args.test in ['all', 'functions']:
        run_function_test(class_analyzer)
    
    if args.test in ['all', 'dependencies']:
        run_dependency_test(dep_analyzer)
    
    if args.test in ['all', 'calls']:
        run_call_chain_test(call_analyzer)
    
    if args.test in ['all', 'lines']:
        run_line_test(line_analyzer)
    
    if args.test in ['all', 'patterns']:
        run_pattern_test(pattern_searcher)
    
    if args.test in ['all', 'visualization']:
        print_section("Visualization Test")
        print("To run visualizations, uncomment the visualization code in main.py")
        # Visualizations are commented out since they require matplotlib,
        # which might not be available in all environments
        
        # run_visualization_test(visualizer)


def run_stats_test(kg):
    """Run tests related to graph statistics"""
    print_section("Knowledge Graph Statistics")
    stats = kg.get_stats()
    print(f"Total Files: {stats.get('total_files', 'N/A')}")
    print(f"Total Functions: {stats.get('total_functions', 'N/A')}")
    print(f"Total Classes: {stats.get('total_classes', 'N/A')}")
    print(f"Total Variables: {stats.get('total_variables', 'N/A')}")
    print(f"Total Imports: {stats.get('total_imports', 'N/A')}")
    print(f"Total Comments: {stats.get('total_comments', 'N/A')}")
    
    build_info = kg.get_build_info()
    if build_info:
        print("\nBuild Information:")
        for key, value in build_info.items():
            print(f"- {key}: {value}")


def run_class_test(class_analyzer):
    """Run tests related to classes and their methods"""
    print_section("Class Analysis")
    
    # Find all classes
    classes = class_analyzer.find_all_classes()
    print(f"Found {len(classes)} classes in the codebase:")
    
    for i, cls in enumerate(classes, 1):
        print(f"{i}. {cls.get('name', 'Unnamed class')}")
        
        # Find methods for this class
        class_data = class_analyzer.find_class_methods(class_id=cls['id'])
        if 'error' not in class_data:
            methods = class_data.get('methods', [])
            print(f"   Methods ({len(methods)}):")
            for method in methods:
                print(f"   - {method.get('name', 'Unnamed method')}")
        print()


def run_function_test(class_analyzer):
    """Run tests related to function information"""
    print_section("Function Analysis")
    
    # Get a list of all functions
    functions = class_analyzer.find_all_functions()
    
    # Show some sample functions
    print(f"Found {len(functions)} functions in the codebase.")
    print("Analyzing some sample functions:\n")
    
    # We'll analyze up to 3 functions that have parameters
    analyzed = 0
    for func in functions:
        if analyzed >= 3:
            break
            
        if func.get('parameters') and len(func.get('parameters')) > 0:
            analyzed += 1
            details = class_analyzer.get_function_details(func.get('name'))
            
            if 'error' not in details:
                print(f"Function: {details.get('name')}")
                print(f"Return Type: {details.get('return_type')}")
                print("Parameters:")
                for param in details.get('parameters', []):
                    param_name = param.get('name')
                    param_type = param.get('type') or 'Not specified'
                    default_value = param.get('default') or 'None'
                    print(f"  - {param_name} (Type: {param_type}, Default: {default_value})")
                print()


def run_dependency_test(dep_analyzer):
    """Run tests related to file dependencies"""
    print_section("Dependency Analysis")
    
    # Find a sample Python file to analyze
    files = dep_analyzer.kg.find_nodes(type='file')
    py_files = [f for f in files if f.get('path', '').endswith('.py')]
    
    if not py_files:
        print("No Python files found in the knowledge graph.")
        return
    
    # Analyze dependencies for a sample file
    sample_file = py_files[0]
    file_path = sample_file.get('path')
    
    print(f"Analyzing dependencies for: {file_path}")
    deps = dep_analyzer.analyze_file_dependencies(file_path)
    
    if 'error' in deps:
        print(f"Error: {deps['error']}")
        return
    
    # Show imports
    imports = deps.get('imports', [])
    print(f"\nImports ({len(imports)}):")
    for imp in imports:
        print(f"  - {imp.get('name', 'Unknown import')}")
    
    # Show files that import this file
    imported_by = deps.get('imported_by', [])
    print(f"\nImported by ({len(imported_by)}):")
    for file_node in imported_by:
        print(f"  - {file_node.get('path', 'Unknown file')}")
    
    # Get dependency graph
    print("\nGenerating dependency graph for all files...")
    dep_graph = dep_analyzer.get_file_dependencies_graph()
    print(f"Dependency graph contains {len(dep_graph)} files.")


def run_call_chain_test(call_analyzer):
    """Run tests related to function call chains"""
    print_section("Function Call Chain Analysis")
    
    # Find functions that call other functions
    functions = call_analyzer.kg.find_nodes(type='function')
    
    # Find a function with calls for testing
    test_func = None
    
    for func in functions:
        func_id = func['id']
        # Check if this function calls others
        calls = call_analyzer.kg.find_edges(source=func_id, relation='CALLS')
        if calls:
            test_func = func
            break
    
    if test_func is None:
        print("No function with calls found in the knowledge graph.")
        return
    
    function_name = test_func.get('name')
    print(f"Analyzing call chain for function: {function_name}")
    
    # Trace function calls
    call_chain = call_analyzer.trace_function_calls(function_name)
    
    if 'error' in call_chain:
        print(f"Error: {call_chain['error']}")
        return
    
    # Format and print the call chain
    chain_text = call_analyzer.format_call_chain(call_chain, include_details=True)
    for line in chain_text:
        print(line)
    
    # Find functions that call our test function
    callers = call_analyzer.find_functions_calling(function_name)
    print(f"\nFunctions that call '{function_name}' ({len(callers)}):")
    for caller in callers:
        print(f"  - {caller.get('name')}")


def run_line_test(line_analyzer):
    """Run tests related to finding elements by line number"""
    print_section("Line Number Analysis")
    
    # Find a file with functions that have line numbers
    files = line_analyzer.kg.find_nodes(type='file')
    
    test_file = None
    test_line = None
    
    # Find a suitable file and line for testing
    for file_node in files:
        file_id = file_node['id']
        file_path = file_node.get('path')
        
        # Find functions in this file
        for edge in line_analyzer.kg.find_edges(source=file_id):
            target_id = edge['target']
            target = line_analyzer.kg.get_node_by_id(target_id)
            
            if target and target.get('type') == 'function' and 'line_number' in target:
                test_file = file_path
                test_line = target['line_number']
                break
        
        if test_file:
            break
    
    if not test_file or not test_line:
        print("No suitable file and line number found for testing.")
        return
    
    print(f"Analyzing elements at file: {test_file}, line: {test_line}")
    
    # Find elements at line
    elements = line_analyzer.find_elements_at_line(test_file, test_line)
    
    if 'error' in elements:
        print(f"Error: {elements['error']}")
        return
    
    # Show exact matches
    exact_matches = elements.get('exact_match', [])
    print(f"\nElements defined at line {test_line} ({len(exact_matches)}):")
    for elem in exact_matches:
        elem_type = elem.get('type', 'Unknown')
        elem_name = elem.get('name', 'Unnamed')
        print(f"  - [{elem_type}] {elem_name}")
    
    # Show containing elements
    containing = elements.get('containing', [])
    print(f"\nElements containing line {test_line} ({len(containing)}):")
    for elem in containing:
        elem_type = elem.get('type', 'Unknown')
        elem_name = elem.get('name', 'Unnamed')
        start = elem.get('start_line', 'Unknown')
        end = elem.get('end_line', 'Unknown')
        print(f"  - [{elem_type}] {elem_name} (lines {start}-{end})")
    
    # Test line range analysis
    range_start = max(1, test_line - 5)
    range_end = test_line + 5
    
    print(f"\nAnalyzing line range {range_start}-{range_end}:")
    range_elements = line_analyzer.find_nodes_by_line_range(test_file, range_start, range_end)
    
    if 'error' in range_elements:
        print(f"Error: {range_elements['error']}")
        return
    
    elements_in_range = range_elements.get('elements', [])
    print(f"Found {len(elements_in_range)} elements in range:")
    for elem in elements_in_range:
        elem_type = elem.get('type', 'Unknown')
        elem_name = elem.get('name', 'Unnamed')
        elem_line = elem.get('line_number', 'Unknown')
        print(f"  - [{elem_type}] {elem_name} at line {elem_line}")


def run_pattern_test(pattern_searcher):
    """Run tests related to pattern searching"""
    print_section("Pattern Searching")
    
    # Find error-prone functions (with many parameters)
    print("Finding error-prone functions (with many parameters):")
    error_prone = pattern_searcher.find_error_prone_functions(param_threshold=3)
    
    print(f"Found {len(error_prone)} functions with 3+ parameters:")
    for i, result in enumerate(error_prone[:5], 1):  # Show top 5
        func = result['function']
        param_count = result['parameter_count']
        file_info = result['file_info']
        file_path = file_info.get('file', {}).get('path', 'Unknown file')
        
        print(f"{i}. {func.get('name')} ({param_count} parameters) in {file_path}")
    
    # Find complex functions
    print("\nFinding complex functions (with many calls):")
    complex_funcs = pattern_searcher.find_complex_functions(complexity_metric='calls', threshold=2)
    
    print(f"Found {len(complex_funcs)} functions with 2+ calls:")
    for i, result in enumerate(complex_funcs[:5], 1):  # Show top 5
        func = result['function']
        complexity = result['complexity']
        file_info = result['file_info']
        file_path = file_info.get('file', {}).get('path', 'Unknown file')
        
        print(f"{i}. {func.get('name')} (complexity: {complexity}) in {file_path}")
    
    # Find unused functions
    print("\nFinding unused functions:")
    unused = pattern_searcher.find_unused_functions()
    
    print(f"Found {len(unused)} potentially unused functions:")
    for i, result in enumerate(unused[:5], 1):  # Show top 5
        func = result['function']
        file_info = result['file_info']
        file_path = file_info.get('file', {}).get('path', 'Unknown file')
        
        print(f"{i}. {func.get('name')} in {file_path}")


def run_visualization_test(visualizer):
    """Run visualization tests"""
    # NOTE: This function is commented out in the main test run
    # since it requires matplotlib which might not be available
    
    # Visualize the knowledge graph (limited to a small number of nodes)
    visualizer.visualize_graph(node_limit=30, title="Code Knowledge Graph Sample")
    
    # Visualize function nodes only
    visualizer.visualize_graph(focus_type='function', node_limit=20, 
                             title="Functions in Code Knowledge Graph")
    
    # Find a function with calls for call graph visualization
    functions = visualizer.kg.find_nodes(type='function')
    for func in functions:
        func_id = func['id']
        calls = visualizer.kg.find_edges(source=func_id, relation='CALLS')
        if calls:
            function_name = func.get('name')
            visualizer.visualize_call_graph(function_name, max_depth=2,
                                          title=f"Call Graph for {function_name}")
            break
    
    # Visualize file dependencies
    visualizer.visualize_file_dependencies(title="File Dependencies")


if __name__ == '__main__':
    main()
