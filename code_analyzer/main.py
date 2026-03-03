"""
CLI entry point for the AI-Based Code Analyzer.
"""

import click
import sys
from pathlib import Path

from code_analyzer import CodeAnalyzer
from code_analyzer.utils import format_analysis_result, is_python_file


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """AI-Based Code Analyzer - Linting, refactoring suggestions, and auto-documentation."""
    pass


@cli.command()
@click.argument('file_path', type=click.Path(exists=True))
@click.option('--format', '-f', type=click.Choice(['text', 'json', 'summary']), default='text',
              help='Output format')
@click.option('--output', '-o', type=click.Path(), default=None,
              help='Output file (optional)')
def analyze(file_path, format, output):
    """Perform full analysis on a Python file."""
    if not is_python_file(file_path):
        click.echo(f"Error: {file_path} is not a Python file", err=True)
        sys.exit(1)
    
    analyzer = CodeAnalyzer()
    result = analyzer.analyze_file(file_path)
    
    if 'error' in result:
        click.echo(f"Error: {result['error']}", err=True)
        sys.exit(1)
    
    formatted = format_analysis_result(result, format)
    
    if output:
        with open(output, 'w') as f:
            f.write(formatted)
        click.echo(f"Analysis saved to: {output}")
    else:
        click.echo(formatted)


@cli.command()
@click.argument('file_path', type=click.Path(exists=True))
@click.option('--format', '-f', type=click.Choice(['text', 'json']), default='text',
              help='Output format')
@click.option('--severity', '-s', type=click.Choice(['all', 'error', 'warning', 'info']), default='all',
              help='Filter by severity')
def lint(file_path, format, severity):
    """Lint a Python file and show issues."""
    if not is_python_file(file_path):
        click.echo(f"Error: {file_path} is not a Python file", err=True)
        sys.exit(1)
    
    analyzer = CodeAnalyzer()
    issues = analyzer.lint_file(file_path)
    
    if 'error' in issues:
        click.echo(f"Error: {issues['error']}", err=True)
        sys.exit(1)
    
    # Filter by severity
    if severity != 'all':
        issues = [i for i in issues if i.get('severity') == severity]
    
    if format == 'json':
        import json
        click.echo(json.dumps(issues, indent=2))
    else:
        if not issues:
            click.echo("✓ No issues found!")
        else:
            click.echo(f"Found {len(issues)} issues:\n")
            for issue in issues:
                line = issue.get('line', '?')
                sev = issue.get('severity', 'info').upper()
                msg = issue.get('message', '')
                cat = issue.get('category', '')
                click.echo(f"  [{sev}] Line {line}: {msg}")
                if cat:
                    click.echo(f"         Category: {cat}")


@cli.command()
@click.argument('file_path', type=click.Path(exists=True))
@click.option('--format', '-f', type=click.Choice(['text', 'json']), default='text',
              help='Output format')
def refactor(file_path, format):
    """Get refactoring suggestions for a Python file."""
    if not is_python_file(file_path):
        click.echo(f"Error: {file_path} is not a Python file", err=True)
        sys.exit(1)
    
    analyzer = CodeAnalyzer()
    suggestions = analyzer.get_refactor_suggestions(file_path)
    
    if 'error' in suggestions:
        click.echo(f"Error: {suggestions['error']}", err=True)
        sys.exit(1)
    
    if format == 'json':
        import json
        click.echo(json.dumps(suggestions, indent=2))
    else:
        if not suggestions:
            click.echo("✓ No refactoring suggestions!")
        else:
            click.echo(f"Found {len(suggestions)} refactoring suggestions:\n")
            for suggestion in suggestions:
                line = suggestion.get('line', '?')
                msg = suggestion.get('message', '')
                cat = suggestion.get('category', '')
                click.echo(f"  Line {line}: {msg}")
                if cat:
                    click.echo(f"         Type: {cat}")


@cli.command()
@click.argument('file_path', type=click.Path(exists=True))
@click.option('--format', '-f', type=click.Choice(['text', 'json']), default='text',
              help='Output format')
def doc(file_path, format):
    """Generate documentation suggestions for a Python file."""
    if not is_python_file(file_path):
        click.echo(f"Error: {file_path} is not a Python file", err=True)
        sys.exit(1)
    
    analyzer = CodeAnalyzer()
    docs = analyzer.generate_documentation(file_path)
    
    if 'error' in docs:
        click.echo(f"Error: {docs['error']}", err=True)
        sys.exit(1)
    
    if format == 'json':
        import json
        click.echo(json.dumps(docs, indent=2))
    else:
        # Coverage summary
        if 'overall_coverage' in docs:
            coverage = docs['overall_coverage']
            click.echo(f"Documentation Coverage: {coverage.get('coverage_percentage', 0)}%")
            click.echo(f"Documented: {coverage.get('documented_items', 0)}/{coverage.get('total_items', 0)}\n")
        
        # Module doc
        if 'module_doc' in docs:
            mod = docs['module_doc']
            status = "✓" if mod.get('has_docstring') else "✗"
            click.echo(f"{status} Module docstring")
        
        # Class docs
        if 'class_docs' in docs:
            for cls in docs['class_docs']:
                status = "✓" if cls.get('has_docstring') else "✗"
                click.echo(f"{status} Class: {cls.get('name', 'Unknown')}")
        
        # Function docs
        if 'function_docs' in docs:
            for func in docs['function_docs']:
                status = "✓" if func.get('has_docstring') else "✗"
                click.echo(f"{status} Function: {func.get('name', 'Unknown')}")


@cli.command()
@click.argument('file_path', type=click.Path(exists=True))
def full(file_path):
    """Run full analysis with detailed output."""
    if not is_python_file(file_path):
        click.echo(f"Error: {file_path} is not a Python file", err=True)
        sys.exit(1)
    
    analyzer = CodeAnalyzer()
    result = analyzer.analyze_file(file_path)
    
    if 'error' in result:
        click.echo(f"Error: {result['error']}", err=True)
        sys.exit(1)
    
    # Print detailed output
    click.echo(format_analysis_result(result, 'text'))


@cli.command()
@click.argument('code', type=str)
def analyze_code(code):
    """Analyze Python code directly from command line."""
    analyzer = CodeAnalyzer()
    result = analyzer.analyze_code(code)
    
    if 'error' in result:
        click.echo(f"Error: {result['error']}", err=True)
        sys.exit(1)
    
    click.echo(format_analysis_result(result, 'text'))


if __name__ == '__main__':
    cli()
