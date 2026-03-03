"""
Refactoring suggestions module for improving code quality and structure.
"""

import ast
import astor
from typing import List, Dict, Any


class Refactorer:
    """Refactoring suggestions engine for code improvement."""
    
    def __init__(self):
        self.suggestions = []
    
    def suggest(self, tree: ast.AST, source_code: str) -> List[Dict[str, Any]]:
        """
        Analyze code and generate refactoring suggestions.
        
        Args:
            tree: Parsed AST tree
            source_code: Original source code
            
        Returns:
            List of refactoring suggestions
        """
        self.suggestions = []
        
        # Analyze various code patterns
        self._suggest_list_comprehensions(tree)
        self._suggest_dict_comprehensions(tree)
        self._suggest_lambda_conversions(tree)
        self._suggest_context_managers(tree)
        self._suggest_property_decorators(tree)
        self._suggest_string_formatting(tree)
        self._suggest_named_tuples(tree)
        self._suggest_dataclasses(tree)
        
        return self.suggestions
    
    def _suggest_list_comprehensions(self, tree: ast.AST):
        """Suggest using list comprehensions instead of loops."""
        for node in ast.walk(tree):
            if isinstance(node, ast.For):
                # Check if the loop is building a list
                if self._is_list_building_loop(node):
                    self.suggestions.append({
                        "type": "list-comprehension",
                        "message": "Consider using a list comprehension instead of appending in a loop",
                        "line": node.lineno,
                        "severity": "info",
                        "category": "performance"
                    })
    
    def _is_list_building_loop(self, node: ast.For) -> bool:
        """Check if a for loop is building a list."""
        if isinstance(node.body[0], ast.Call):
            if isinstance(node.body[0].func, ast.Attribute):
                if node.body[0].func.attr == 'append':
                    return True
        return False
    
    def _suggest_dict_comprehensions(self, tree: ast.AST):
        """Suggest using dict comprehensions."""
        for node in ast.walk(tree):
            if isinstance(node, ast.For):
                # Check if building a dict
                if len(node.body) > 0 and isinstance(node.body[0], ast.Call):
                    if isinstance(node.body[0].func, ast.Attribute):
                        if node.body[0].func.attr == 'update':
                            self.suggestions.append({
                                "type": "dict-comprehension",
                                "message": "Consider using a dict comprehension instead of update() in a loop",
                                "line": node.lineno,
                                "severity": "info",
                                "category": "performance"
                            })
    
    def _suggest_lambda_conversions(self, tree: ast.AST):
        """Suggest using lambda for simple functions."""
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # Check if function is simple enough for lambda
                if self._is_simple_function(node):
                    self.suggestions.append({
                        "type": "lambda",
                        "message": f"Function '{node.name}' is simple enough to be a lambda",
                        "line": node.lineno,
                        "severity": "info",
                        "category": "style"
                    })
    
    def _is_simple_function(self, node: ast.FunctionDef) -> bool:
        """Check if a function is simple enough to be a lambda."""
        if len(node.body) != 1:
            return False
        
        if not isinstance(node.body[0], ast.Return):
            return False
        
        # Check for complex logic
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.For, ast.While)):
                return False
        
        return True
    
    def _suggest_context_managers(self, tree: ast.AST):
        """Suggest using context managers for resource management."""
        for node in ast.walk(tree):
            if isinstance(node, ast.Try):
                # Check for open/close patterns
                if self._has_file_handling(node):
                    self.suggestions.append({
                        "type": "context-manager",
                        "message": "Consider using 'with' statement for file handling",
                        "line": node.lineno,
                        "severity": "info",
                        "category": "resource-management"
                    })
    
    def _has_file_handling(self, node: ast.Try) -> bool:
        """Check if try block handles files."""
        for child in ast.walk(node):
            if isinstance(child, ast.Call):
                if isinstance(child.func, ast.Name):
                    if child.func.id in ('open', 'file'):
                        return True
        return False
    
    def _suggest_property_decorators(self, tree: ast.AST):
        """Suggest using @property for simple getters."""
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                if node.name.startswith('get_') and len(node.args.args) == 1:
                    self.suggestions.append({
                        "type": "property",
                        "message": f"Consider using @property decorator instead of 'get_{node.name[4:]}' method",
                        "line": node.lineno,
                        "severity": "info",
                        "category": "style"
                    })
    
    def _suggest_string_formatting(self, tree: ast.AST):
        """Suggest using f-strings or format()."""
        for node in ast.walk(tree):
            if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod):
                if isinstance(node.left, ast.Str):
                    self.suggestions.append({
                        "type": "string-formatting",
                        "message": "Consider using f-strings or str.format() instead of % formatting",
                        "line": node.lineno,
                        "severity": "info",
                        "category": "style"
                    })
    
    def _suggest_named_tuples(self, tree: ast.AST):
        """Suggest using namedtuples for simple data structures."""
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                if self._is_simple_data_class(node):
                    self.suggestions.append({
                        "type": "namedtuple",
                        "message": f"Consider using namedtuple or dataclass for '{node.name}'",
                        "line": node.lineno,
                        "severity": "info",
                        "category": "style"
                    })
    
    def _is_simple_data_class(self, node: ast.ClassDef) -> bool:
        """Check if a class is a simple data class."""
        # Check if class only has attributes
        has_only_attributes = all(
            isinstance(item, (ast.Assign, ast.AnnAssign, ast.FunctionDef))
            for item in node.body
        )
        
        if not has_only_attributes:
            return False
        
        # Check if there are no complex methods
        methods = [item for item in node.body if isinstance(item, ast.FunctionDef)]
        if len(methods) > 0:
            return False
        
        return True
    
    def _suggest_dataclasses(self, tree: ast.AST):
        """Suggest using @dataclass decorator."""
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                if self._should_be_dataclass(node):
                    self.suggestions.append({
                        "type": "dataclass",
                        "message": f"Consider using @dataclass decorator for '{node.name}'",
                        "line": node.lineno,
                        "severity": "info",
                        "category": "modern-python"
                    })
    
    def _should_be_dataclass(self, node: ast.ClassDef) -> bool:
        """Check if a class should be a dataclass."""
        # Has __init__ method with multiple parameters
        init_method = None
        for item in node.body:
            if isinstance(item, ast.FunctionDef) and item.name == '__init__':
                init_method = item
                break
        
        if not init_method:
            return False
        
        # Check if __init__ is just setting attributes
        if len(init_method.body) < 2:
            return False
        
        # Check if all statements are self.attr = value
        for stmt in init_method.body:
            if isinstance(stmt, ast.Assign):
                if not isinstance(stmt.targets[0], ast.Attribute):
                    return False
                if not isinstance(stmt.targets[0].value, ast.Name):
                    return False
                if stmt.targets[0].value.id != 'self':
                    return False
            elif not isinstance(stmt, ast.Expr):
                return False
        
        return True
