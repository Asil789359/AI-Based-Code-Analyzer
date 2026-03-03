"""
AST (Abstract Syntax Tree) parsing module for deep code analysis.
"""

import ast
import astor
from typing import Dict, List, Any


class ASTParser:
    """Parser for analyzing Python AST to extract code structure and metadata."""
    
    def __init__(self):
        self.analysis_results = {}
    
    def analyze(self, tree: ast.AST, source_code: str) -> Dict[str, Any]:
        """
        Perform comprehensive AST analysis on the source code.
        
        Args:
            tree: Parsed AST tree
            source_code: Original source code
            
        Returns:
            Dictionary containing AST analysis results
        """
        analysis = {
            "file_info": self._extract_file_info(tree, source_code),
            "imports": self._extract_imports(tree),
            "functions": self._extract_functions(tree),
            "classes": self._extract_classes(tree),
            "complexity": self._calculate_complexity(tree),
            "naming_conventions": self._check_naming_conventions(tree)
        }
        
        return analysis
    
    def _extract_file_info(self, tree: ast.AST, source_code: str) -> Dict[str, Any]:
        """Extract basic file information."""
        lines = source_code.split('\n')
        return {
            "total_lines": len(lines),
            "non_empty_lines": len([line for line in lines if line.strip()]),
            "code_lines": len([line for line in lines if line.strip() and not line.strip().startswith('#')]),
            "comment_lines": len([line for line in lines if line.strip().startswith('#')])
        }
    
    def _extract_imports(self, tree: ast.AST) -> List[Dict[str, Any]]:
        """Extract all import statements."""
        imports = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append({
                        "type": "import",
                        "module": alias.name,
                        "alias": alias.asname,
                        "line": node.lineno
                    })
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                for alias in node.names:
                    imports.append({
                        "type": "from_import",
                        "module": module,
                        "name": alias.name,
                        "alias": alias.asname,
                        "line": node.lineno,
                        "level": node.level
                    })
        
        return imports
    
    def _extract_functions(self, tree: ast.AST) -> List[Dict[str, Any]]:
        """Extract all function definitions."""
        functions = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                func_info = {
                    "name": node.name,
                    "line": node.lineno,
                    "end_line": node.end_lineno,
                    "is_async": isinstance(node, ast.AsyncFunctionDef),
                    "arguments": self._extract_arguments(node.args),
                    "decorators": [self._get_decorator_name(d) for d in node.decorator_list],
                    "returns": self._get_return_annotation(node.returns),
                    "docstring": ast.get_docstring(node),
                    "complexity": self._calculate_function_complexity(node)
                }
                functions.append(func_info)
        
        return functions
    
    def _extract_arguments(self, args: ast.arguments) -> List[Dict[str, Any]]:
        """Extract function arguments with their defaults."""
        arguments = []
        
        # Extract positional arguments
        for arg in args.args:
            arguments.append({
                "name": arg.arg,
                "annotation": self._get_annotation(arg.annotation),
                "line": arg.lineno
            })
        
        # Extract keyword-only arguments
        for arg in args.kwonlyargs:
            arguments.append({
                "name": arg.arg,
                "annotation": self._get_annotation(arg.annotation),
                "line": arg.lineno,
                "kwonly": True
            })
        
        # Extract *args and **kwargs
        if args.vararg:
            arguments.append({
                "name": args.vararg.arg,
                "annotation": self._get_annotation(args.vararg.annotation),
                "line": args.vararg.lineno,
                "is_vararg": True
            })
        
        if args.kwarg:
            arguments.append({
                "name": args.kwarg.arg,
                "annotation": self._get_annotation(args.kwarg.annotation),
                "line": args.kwarg.lineno,
                "is_kwarg": True
            })
        
        return arguments
    
    def _extract_classes(self, tree: ast.AST) -> List[Dict[str, Any]]:
        """Extract all class definitions."""
        classes = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                class_info = {
                    "name": node.name,
                    "line": node.lineno,
                    "end_line": node.end_lineno,
                    "bases": [self._get_name(base) for base in node.bases],
                    "decorators": [self._get_decorator_name(d) for d in node.decorator_list],
                    "docstring": ast.get_docstring(node),
                    "methods": [m.name for m in node.body if isinstance(m, ast.FunctionDef)],
                    "fields": self._extract_class_fields(node)
                }
                classes.append(class_info)
        
        return classes
    
    def _extract_class_fields(self, node: ast.ClassDef) -> List[str]:
        """Extract class-level field assignments."""
        fields = []
        
        for item in node.body:
            if isinstance(item, ast.Assign):
                for target in item.targets:
                    if isinstance(target, ast.Name):
                        fields.append(target.id)
            elif isinstance(item, ast.AnnAssign):
                if isinstance(item.target, ast.Name):
                    fields.append(item.target.id)
        
        return fields
    
    def _calculate_complexity(self, tree: ast.AST) -> Dict[str, Any]:
        """Calculate overall code complexity metrics."""
        total_functions = 0
        total_classes = 0
        total_loops = 0
        total_conditionals = 0
        
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                total_functions += 1
            elif isinstance(node, ast.ClassDef):
                total_classes += 1
            elif isinstance(node, (ast.For, ast.While)):
                total_loops += 1
            elif isinstance(node, (ast.If, ast.IfExp)):
                total_conditionals += 1
        
        return {
            "function_count": total_functions,
            "class_count": total_classes,
            "loop_count": total_loops,
            "conditional_count": total_conditionals,
            "total_complexity_score": total_functions * 2 + total_classes * 3 + total_loops + total_conditionals
        }
    
    def _calculate_function_complexity(self, func_node: ast.FunctionDef) -> int:
        """Calculate cyclomatic complexity for a single function."""
        complexity = 1
        
        for node in ast.walk(func_node):
            if isinstance(node, (ast.If, ast.While, ast.For, ast.ExceptHandler)):
                complexity += 1
            elif isinstance(node, ast.BoolOp):
                complexity += len(node.values) - 1
        
        return complexity
    
    def _check_naming_conventions(self, tree: ast.AST) -> Dict[str, Any]:
        """Check naming conventions in the code."""
        issues = []
        
        for node in ast.walk(tree):
            # Check function names (should be snake_case)
            if isinstance(node, ast.FunctionDef):
                if not node.name.islower() and not '_' in node.name:
                    issues.append({
                        "type": "naming",
                        "message": f"Function '{node.name}' should use snake_case",
                        "line": node.lineno,
                        "severity": "warning"
                    })
            
            # Check class names (should be PascalCase)
            elif isinstance(node, ast.ClassDef):
                if not node.name[0].isupper():
                    issues.append({
                        "type": "naming",
                        "message": f"Class '{node.name}' should use PascalCase",
                        "line": node.lineno,
                        "severity": "warning"
                    })
            
            # Check constant names (should be UPPER_CASE)
            elif isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        if target.id.isupper() and not isinstance(node.value, (ast.Str, ast.Constant)):
                            issues.append({
                                "type": "naming",
                                "message": f"Constant '{target.id}' should use UPPER_CASE",
                                "line": node.lineno,
                                "severity": "info"
                            })
        
        return {"issues": issues}
    
    def _get_decorator_name(self, decorator: ast.AST) -> str:
        """Get the name of a decorator."""
        if isinstance(decorator, ast.Name):
            return decorator.id
        elif isinstance(decorator, ast.Call):
            return self._get_decorator_name(decorator.func)
        elif isinstance(decorator, ast.Attribute):
            return decorator.attr
        return "unknown"
    
    def _get_return_annotation(self, returns: ast.AST) -> str:
        """Get return type annotation as string."""
        if returns:
            return astor.to_source(returns).strip()
        return None
    
    def _get_annotation(self, annotation: ast.AST) -> str:
        """Get type annotation as string."""
        if annotation:
            try:
                return astor.to_source(annotation).strip()
            except:
                return "unknown"
        return None
    
    def _get_name(self, node: ast.AST) -> str:
        """Get the name from a node."""
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            return node.attr
        elif isinstance(node, ast.Constant):
            return str(node.value)
        return "unknown"
