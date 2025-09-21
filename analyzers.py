import re, ast
from typing import List, Dict, Any
import io

def split_patches(diff_text: str):
    # Very simple splitter: split by 'diff --git' occurrences
    parts = []
    for chunk in diff_text.split('diff --git'):
        chunk = chunk.strip()
        if not chunk:
            continue
        parts.append('diff --git ' + chunk)
    return parts

def extract_file_and_patch(part: str):
    # Try to find the file path after a+++ b--- markers or the '+++ b/' line
    m = re.search(r'\+\+\+ b/(.+)', part)
    if m:
        filepath = m.group(1).strip()
    else:
        # fallback: try to parse the a/ b/ lines
        m2 = re.search(r'diff --git a/(.+?) b/(.+?)\n', part)
        if m2:
            filepath = m2.group(2).strip()
        else:
            filepath = 'unknown'
    return filepath, part

def analyze_python_code(code: str) -> List[Dict[str, Any]]:
    issues = []
    try:
        tree = ast.parse(code)
    except Exception as e:
        issues.append({'type': 'parse_error', 'message': str(e)})
        return issues
    # Rule: check for missing module/function/class docstrings
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)):
            doc = ast.get_docstring(node)
            if doc is None:
                issues.append({'type': 'missing_docstring', 'lineno': getattr(node, 'lineno', None),
                               'message': f'Missing docstring for {type(node).__name__}'})
    # Rule: check for 'eval' usage
    class EvalVisitor(ast.NodeVisitor):
        def visit_Call(self, node):
            try:
                func = node.func
                if isinstance(func, ast.Name) and func.id == 'eval':
                    issues.append({'type': 'use_of_eval', 'lineno': node.lineno, 'message': 'Use of eval detected'})
            except Exception:
                pass
            self.generic_visit(node)
    EvalVisitor().visit(tree)
    # Rule: detect very long functions (> 60 lines)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            start = node.lineno
            end = getattr(node, 'end_lineno', None)
            if end and (end - start) > 60:
                issues.append({'type': 'long_function', 'lineno': start, 'message': f'Function longer than 60 lines ({end-start})'})
    # Rule: naive unused imports (very conservative): collect imports and names used
    imports = []
    class ImportCollector(ast.NodeVisitor):
        def visit_Import(self, node):
            for n in node.names:
                imports.append({'name': n.asname or n.name.split('.')[0], 'lineno': node.lineno})
        def visit_ImportFrom(self, node):
            module = node.module or ''
            for n in node.names:
                imports.append({'name': n.asname or n.name, 'lineno': node.lineno})
    ImportCollector().visit(tree)
    # Collect names used
    used_names = set()
    class NameCollector(ast.NodeVisitor):
        def visit_Name(self, node):
            used_names.add(node.id)
    NameCollector().visit(tree)
    for im in imports:
        if im['name'] not in used_names:
            issues.append({'type': 'unused_import', 'lineno': im['lineno'], 'message': f"Unused import '{im['name']}'"})
    return issues

def analyze_diff(diff_text: str):
    report = {'summary': {}, 'files': []}
    parts = split_patches(diff_text)
    total_issues = 0
    for p in parts:
        filepath, patch = extract_file_and_patch(p)
        # Attempt to extract the new file contents from the patch (naively)
        # We'll collect lines that start with '+' (but exclude '+++ b/...')
        new_lines = []
        for line in patch.splitlines():
            if line.startswith('+++ ') or line.startswith('--- '):
                continue
            if line.startswith('+'):
                new_lines.append(line[1:])
        new_code = '\n'.join(new_lines)
        file_report = {'file': filepath, 'issues': []}
        if filepath.endswith('.py') and new_code.strip():
            issues = analyze_python_code(new_code)
            file_report['issues'] = issues
            total_issues += len(issues)
        else:
            # Basic checks for other files: flag large additions
            added_lines = sum(1 for ln in patch.splitlines() if ln.startswith('+') and not ln.startswith('+++'))
            if added_lines > 500:
                file_report['issues'].append({'type': 'large_addition', 'message': f'Large addition: {added_lines} lines'})
        report['files'].append(file_report)
    report['summary']['total_files'] = len(parts)
    report['summary']['total_issues'] = total_issues
    return report
