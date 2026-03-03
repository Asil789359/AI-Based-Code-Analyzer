"""
Linting module for static code analysis and issue detection.
"""

import ast
import re
from typing import List, Dict, Any


class Linter:
    """Linter for detecting code issues, bugs, and code smells."""
    
    def __init__(self):
        self.issues = []
        
        # Common patterns that may indicate issues
        self.bad_patterns = [
            (r'pass\s*$', "Empty block detected - consider using '...' or adding logic"),
            (r'except:', "Bare except clause - specify exception type"),
            (r'from\s+\w+\s+import\s+\*', "Wildcard import - import specific names"),
            (r'==\s*(True|False|None)', "Compare to True/False/None - use 'is' operator"),
            (r'if\s+[a-zA-Z_][a-zA-Z0-9_]*\s*:', "Implicit boolean - be explicit"),
            (r'print\s*\(', "Print statement found - consider logging"),
            (r'eval\s*\(', "eval() usage - potential security risk"),
            (r'exec\s*\(', "exec() usage - potential security risk"),
        ]
    
    def lint(self, tree: ast.AST, source_code: str) -> List[Dict[str, Any]]:
        """
        Lint the source code and return a list of issues.
        
        Args:
            tree: Parsed AST tree
            source_code: Original source code
            
        Returns:
            List of lint issues found
        """
        self.issues = []
        lines = source_code.split('\n')
        
        # Perform AST-based checks
        self._check_ast_issues(tree)
        
        # Perform pattern-based checks
        self._check_pattern_issues(source_code, lines)
        
        # Perform best practice checks
        self._check_best_practices(tree, source_code)
        
        return self.issues
    
    def _check_ast_issues(self, tree: ast.AST):
        """Check for AST-level issues."""
        for node in ast.walk(tree):
            # Check for unused variables
            self._check_unused_variables(node)
            
            # Check for complex functions
            self._check_complex_functions(node)
            
            # Check for deep nesting
            self._check_nesting_depth(node)
            
            # Check for long lines
            self._check_long_lines(node)
            
            # Check for redundant code
            self._check_redundant_code(node)
            
            # Check for mutable default arguments
            self._check_mutable_defaults(node)
            
            # Check for shadowing builtins
            self._check_builtin_shadowing(node)
    
    def _check_unused_variables(self, node: ast.AST):
        """Check for unused variables."""
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    # Check if variable is used later
                    var_name = target.id
                    if var_name.startswith('_'):
                        self.issues.append({
                            "type": "convention",
                            "message": f"Unused variable '{var_name}' - prefix with _ to indicate unused",
                            "line": node.lineno,
                            "severity": "info",
                            "category": "unused-variable"
                        })
    
    def _check_complex_functions(self, node: ast.AST):
        """Check for overly complex functions."""
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            complexity = self._calculate_complexity(node)
            
            if complexity > 10:
                self.issues.append({
                    "type": "complexity",
                    "message": f"Function '{node.name}' has high complexity ({complexity}). Consider refactoring.",
                    "line": node.lineno,
                    "severity": "warning",
                    "category": "high-complexity"
                })
            
            # Check function length
            if node.end_lineno and node.lineno:
                func_length = node.end_lineno - node.lineno
                if func_length > 50:
                    self.issues.append({
                        "type": "convention",
                        "message": f"Function '{node.name}' is {func_length} lines - consider breaking into smaller functions",
                        "line": node.lineno,
                        "severity": "info",
                        "category": "long-function"
                    })
    
    def _check_nesting_depth(self, node: ast.AST):
        """Check for excessive nesting depth."""
        depth = self._get_nesting_depth(node)
        
        if depth > 4:
            self.issues.append({
                "type": "convention",
                "message": f"Nesting depth of {depth} exceeds recommended maximum of 4",
                "line": node.lineno,
                "severity": "warning",
                "category": "deep-nesting"
            })
    
    def _get_nesting_depth(self, node: ast.AST, current_depth=0):
        """Calculate the nesting depth of a node."""
        max_depth = current_depth
        
        for child in ast.iter_child_nodes(node):
            child_depth = self._get_nesting_depth(child, current_depth + 1)
            max_depth = max(max_depth, child_depth)
        
        return max_depth
    
    def _check_long_lines(self, node: ast.AST):
        """Check for lines that are too long."""
        # This will be handled in pattern checking
        pass
    
    def _check_redundant_code(self, node: ast.AST):
        """Check for redundant code patterns."""
        # Check for redundant else after return
        if isinstance(node, ast.If):
            if node.body and isinstance(node.body[-1], (ast.Return, ast.Raise)):
                if node.orelse and isinstance(node.orelse[0], ast.If):
                    self.issues.append({
                        "type": "convention",
                        "message": "Redundant else/elif after return statement",
                        "line": node.lineno,
                        "severity": "info",
                        "category": "redundant-code"
                    })
    
    def _check_mutable_defaults(self, node: ast.AST):
        """Check for mutable default arguments."""
        if isinstance(node, ast.FunctionDef):
            for arg in node.args.defaults:
                if isinstance(arg, (ast.List, ast.Dict, ast.Set)):
                    self.issues.append({
                        "type": "bug",
                        "message": f"Mutable default argument detected - use None and set in function body",
                        "line": node.lineno,
                        "severity": "error",
                        "category": "mutable-default"
                    })
    
    def _check_builtin_shadowing(self, node: ast.AST):
        """Check for shadowing built-in names."""
        builtins = {'list', 'dict', 'set', 'str', 'int', 'float', 'bool', 'type', 'object', 'range', 'len', 'print', 'input'}
        
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    if target.id in builtins:
                        self.issues.append({
                            "type": "convention",
                            "message": f"Redefining built-in '{target.id}' - use a different name",
                            "line": node.lineno,
                            "severity": "warning",
                            "category": "builtin-shadowing"
                        })
    
    def _check_pattern_issues(self, source_code: str, lines: List[str]):
        """Check for pattern-based issues."""
        for i, line in enumerate(lines, 1):
            # Check line length
            if len(line) > 120:
                self.issues.append({
                    "type": "convention",
                    "message": f"Line too long ({len(line)} characters, recommended max 120)",
                    "line": i,
                    "severity": "info",
                    "category": "line-length"
                })
            
            # Check for trailing whitespace
            if line.rstrip() != line:
                self.issues.append({
                    "type": "convention",
                    "message": "Trailing whitespace",
                    "line": i,
                    "severity": "info",
                    "category": "whitespace"
                })
            
            # Check for tabs (should use spaces)
            if '\t' in line:
                self.issues.append({
                    "type": "convention",
                    "message": "Tab character found - use spaces for indentation",
                    "line": i,
                    "severity": "info",
                    "category": "indentation"
                })
            
            # Check bad patterns
            for pattern, message in self.bad_patterns:
                if re.search(pattern, line):
                    self.issues.append({
                        "type": "best-practice",
                        "message": message,
                        "line": i,
                        "severity": "warning",
                        "category": "pattern"
                    })
    
    def _check_best_practices(self, tree: ast.AST, source_code: str):
        """Check for Python best practices."""
        # Check for docstrings
        if isinstance(tree, ast.Module):
            if not ast.get_docstring(tree):
                self.issues.append({
                    "type": "convention",
                    "message": "Module missing docstring",
                    "line": 1,
                    "severity": "info",
                    "category": "documentation"
                })
        
        # Check for proper exception handling
        for node in ast.walk(tree):
            if isinstance(node, ast.Try):
                if not node.handlers:
                    self.issues.append({
                        "type": "convention",
                        "message": "Bare try block - add exception handlers",
                        "line": node.lineno,
                        "severity": "warning",
                        "category": "exception-handling"
                    })
    
    def _calculate_complexity(self, func_node: ast.FunctionDef) -> int:
        """Calculate cyclomatic complexity for a function."""
        complexity = 1
        
        for node in ast.walk(func_node):
            if isinstance(node, (ast.If, ast.While, ast.For, ast.ExceptHandler)):
                complexity += 1
            elif isinstance(node, ast.BoolOp):
                complexity += len(node.values) - 1
        
        return complexity
