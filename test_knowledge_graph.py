#!/usr/bin/env python3
"""
Test script for the knowledge graph analyzer
Tests all functionality using the real knowledge graph data
"""

import os
import json
from kg_analyzer import (
    KnowledgeGraph, 
    ClassFunctionAnalyzer,
    DependencyAnalyzer,
    CallChainAnalyzer,
    LineAnalyzer,
    PatternSearcher
)

# Test configuration
GRAPH_FILE = 'compression/python_code_knowledge_graph.json'

def print_test_header(title):
    """Print a test header with formatting"""
    print("\n" + "="*50)
    print(f"TEST: {title}")
    print("="*50)

def test_load_graph():
    """Test loading the knowledge graph"""
    print_test_header("Loading Knowledge Graph")
    
    try:
        kg = KnowledgeGraph(GRAPH_FILE)
        print(f"Success! Loaded knowledge graph with {len(kg.nodes)} nodes and {len(kg.edges)} edges")
        
        # Show metadata
        stats = kg.get_stats()
        print("\nCodebase Statistics:")
        print(f"- Files: {stats.get('total_files', 'N/A')}")
        print(f"- Functions: {stats.get('total_functions', 'N/A')}")
        print(f"- Classes: {stats.get('total_classes', 'N/A')}")
        print(f"- Variables: {stats.get('total_variables', 'N/A')}")
        print(f"- Imports: {stats.get('total_imports', 'N/A')}")
        
        return kg
    except Exception as e:
        print(f"Failed to load knowledge graph: {str(e)}")
        return None

def test_class_analysis(kg):
    """Test class analysis functionality"""
    print_test_header("Class Analysis")
    
    try:
        analyzer = ClassFunctionAnalyzer(kg)
        
        # Find all classes
        classes = analyzer.find_all_classes()
        print(f"Found {len(classes)} classes in the codebase")
        
        if classes:
            # Select first class for testing
            test_class = classes[0]
            class_name = test_class.get('name', 'Unknown class')
            class_id = test_class['id']
            
            print(f"\nAnalyzing class: {class_name}")
            
            # Get methods for this class
            result = analyzer.find_class_methods(class_id=class_id)
            
            if 'error' not in result:
                methods = result.get('methods', [])
                print(f"Found {len(methods)} methods:")
                for method in methods:
                    print(f"- {method.get('name', 'Unknown method')}")
            else:
                print(f"Error: {result['error']}")
        
        print("\nTest completed successfully")
        return True
    except Exception as e:
        print(f"Test failed: {str(e)}")
        return False

def test_function_analysis(kg):
    """Test function analysis functionality"""
    print_test_header("Function Analysis")
    
    try:
        analyzer = ClassFunctionAnalyzer(kg)
        
        # Find all functions
        functions = analyzer.find_all_functions()
        print(f"Found {len(functions)} functions in the codebase")
        
        if functions:
            # Find a function with parameters to test
            test_func = None
            
            for func in functions:
                if func.get('parameters', []):
                    test_func = func
                    break
            
            if test_func:
                function_name = test_func.get('name', 'Unknown function')
                print(f"\nAnalyzing function: {function_name}")
                
                # Get function details
                details = analyzer.get_function_details(function_name)
                
                if 'error' not in details:
                    print(f"Function name: {details.get('name')}")
                    print(f"Return type: {details.get('return_type')}")
                    print("Parameters:")
                    for param in details.get('parameters', []):
                        param_name = param.get('name', 'Unknown')
                        param_type = param.get('type') or 'Not specified'
                        default = param.get('default') or 'None'
                        print(f"- {param_name} (Type: {param_type}, Default: {default})")
                else:
                    print(f"Error: {details['error']}")
        
        print("\nTest completed successfully")
        return True
    except Exception as e:
        print(f"Test failed: {str(e)}")
        return False

def test_dependency_analysis(kg):
    """Test dependency analysis functionality"""
    print_test_header("Dependency Analysis")
    
    try:
        analyzer = DependencyAnalyzer(kg)
        
        # Find files to test with
        files = kg.find_nodes(type='file')
        print(f"Found {len(files)} files in the codebase")
        
        if files:
            # Select first file for testing
            test_file = files[0]
            file_path = test_file.get('path', 'Unknown file')
            
            print(f"\nAnalyzing dependencies for: {file_path}")
            
            # Analyze file dependencies
            result = analyzer.analyze_file_dependencies(file_path)
            
            if 'error' not in result:
                imports = result.get('imports', [])
                imported_by = result.get('imported_by', [])
                
                print(f"Imports ({len(imports)}):")
                for imp in imports[:5]:  # Show first 5
                    print(f"- {imp.get('name', 'Unknown import')}")
                
                print(f"\nImported by ({len(imported_by)}):")
                for file_node in imported_by[:5]:  # Show first 5
                    print(f"- {file_node.get('path', 'Unknown file')}")
            else:
                print(f"Error: {result['error']}")
            
            # Test dependency graph
            print("\nGenerating dependency graph:")
            dep_graph = analyzer.get_file_dependencies_graph(file_path)
            if 'error' not in dep_graph:
                print(f"Successfully created dependency graph for {file_path}")
            else:
                print(f"Error: {dep_graph['error']}")
        
        print("\nTest completed successfully")
        return True
    except Exception as e:
        print(f"Test failed: {str(e)}")
        return False

def test_call_chain_analysis(kg):
    """Test call chain analysis functionality"""
    print_test_header("Call Chain Analysis")
    
    try:
        analyzer = CallChainAnalyzer(kg)
        
        # Find functions to test with
        functions = kg.find_nodes(type='function')
        
        # Find a function that calls other functions
        test_func = None
        for func in functions:
            func_id = func['id']
            calls = kg.find_edges(source=func_id, relation='CALLS')
            
            if calls:
                test_func = func
                break
        
        if test_func:
            function_name = test_func.get('name', 'Unknown function')
            print(f"\nTracing calls for function: {function_name}")
            
            # Trace function calls
            result = analyzer.trace_function_calls(function_name, max_depth=2)
            
            if 'error' not in result:
                # Format and display call chain
                formatted = analyzer.format_call_chain(result)
                for line in formatted:
                    print(line)
                
                # Find functions calling this function
                callers = analyzer.find_functions_calling(function_name)
                print(f"\nFunctions calling {function_name} ({len(callers)}):")
                for caller in callers[:5]:  # Show first 5
                    print(f"- {caller.get('name', 'Unknown function')}")
            else:
                print(f"Error: {result['error']}")
        else:
            print("No suitable function found with calls")
        
        print("\nTest completed successfully")
        return True
    except Exception as e:
        print(f"Test failed: {str(e)}")
        return False

def test_line_analysis(kg):
    """Test line analysis functionality"""
    print_test_header("Line Analysis")
    
    try:
        analyzer = LineAnalyzer(kg)
        
        # Find a file and line to test with
        files = kg.find_nodes(type='file')
        
        test_file = None
        test_line = None
        
        # Find a file with functions that have line numbers
        for file_node in files:
            file_id = file_node['id']
            file_path = file_node.get('path')
            
            # Find connections to the file
            connections = kg.get_connected_nodes(file_id)
            
            for conn in connections:
                node = conn['node']
                
                if 'line_number' in node:
                    test_file = file_path
                    test_line = node['line_number']
                    break
            
            if test_file:
                break
        
        if test_file and test_line:
            print(f"\nFinding elements at file: {test_file}, line: {test_line}")
            
            # Find elements at line
            result = analyzer.find_elements_at_line(test_file, test_line)
            
            if 'error' not in result:
                exact = result.get('exact_match', [])
                containing = result.get('containing', [])
                
                print(f"Elements at line {test_line}:")
                for elem in exact:
                    print(f"- [{elem.get('type')}] {elem.get('name', 'Unnamed')}")
                
                print(f"\nElements containing line {test_line}:")
                for elem in containing:
                    print(f"- [{elem.get('type')}] {elem.get('name', 'Unnamed')}")
                
                # Test line range
                start_line = max(1, test_line - 5)
                end_line = test_line + 5
                
                print(f"\nFinding elements in range: {start_line}-{end_line}")
                range_result = analyzer.find_nodes_by_line_range(test_file, start_line, end_line)
                
                if 'error' not in range_result:
                    elements = range_result.get('elements', [])
                    print(f"Found {len(elements)} elements in range")
                else:
                    print(f"Error: {range_result['error']}")
            else:
                print(f"Error: {result['error']}")
        else:
            print("No suitable file and line found for testing")
        
        print("\nTest completed successfully")
        return True
    except Exception as e:
        print(f"Test failed: {str(e)}")
        return False

def test_pattern_search(kg):
    """Test pattern searching functionality"""
    print_test_header("Pattern Search")
    
    try:
        searcher = PatternSearcher(kg)
        
        # Test finding error-prone functions
        print("\nSearching for error-prone functions (with many parameters):")
        results = searcher.find_error_prone_functions(param_threshold=3)
        
        print(f"Found {len(results)} functions with 3+ parameters")
        for i, result in enumerate(results[:3], 1):  # Show first 3
            func = result['function']
            param_count = result['parameter_count']
            print(f"{i}. {func.get('name')} ({param_count} parameters)")
        
        # Test finding complex functions
        print("\nSearching for complex functions:")
        results = searcher.find_complex_functions(complexity_metric='calls', threshold=2)
        
        print(f"Found {len(results)} complex functions")
        for i, result in enumerate(results[:3], 1):  # Show first 3
            func = result['function']
            complexity = result['complexity']
            print(f"{i}. {func.get('name')} (complexity: {complexity})")
        
        # Test pattern search generic function
        print("\nTesting generic pattern search:")
        results = searcher.find_pattern('error-prone', '4')
        
        print(f"Found {len(results)} functions with 4+ parameters")
        
        print("\nTest completed successfully")
        return True
    except Exception as e:
        print(f"Test failed: {str(e)}")
        return False

def run_all_tests():
    """Run all tests"""
    print("Starting all tests for Knowledge Graph Analyzer")
    
    # First, test loading the graph
    kg = test_load_graph()
    
    if kg is None:
        print("Critical failure: Could not load knowledge graph. Aborting tests.")
        return
    
    # Run all other tests
    tests = [
        ("Class Analysis", test_class_analysis),
        ("Function Analysis", test_function_analysis),
        ("Dependency Analysis", test_dependency_analysis),
        ("Call Chain Analysis", test_call_chain_analysis),
        ("Line Analysis", test_line_analysis),
        ("Pattern Search", test_pattern_search)
    ]
    
    results = []
    
    for name, test_func in tests:
        try:
            print(f"\nRunning test: {name}")
            success = test_func(kg)
            results.append((name, success))
        except Exception as e:
            print(f"Unexpected error in {name} test: {str(e)}")
            results.append((name, False))
    
    # Print summary
    print("\n" + "="*50)
    print("TEST SUMMARY")
    print("="*50)
    
    all_passed = True
    for name, success in results:
        status = "PASS" if success else "FAIL"
        all_passed = all_passed and success
        print(f"{name}: {status}")
    
    if all_passed:
        print("\nAll tests passed successfully!")
    else:
        print("\nSome tests failed. Please check the output above for details.")

if __name__ == '__main__':
    run_all_tests()
