import ast
import re
from .base import BaseAnalyzer

ALLOWED_SINGLE_CHARS = {'i', 'j', 'k', 'n', 'x', 'y', 'z', '_', 'e', 'f'}


class PythonAnalyzer(BaseAnalyzer):
    def analyze(self, code: str) -> dict:
        lines = code.splitlines()
        metrics = self._basic_metrics(lines)
        warnings = []

        try:
            tree = ast.parse(code)
        except SyntaxError as exc:
            warnings.append({
                "type": "syntax_error",
                "severity": "high",
                "message": f"Syntax error at line {exc.lineno}: {exc.msg}",
                "line": exc.lineno,
            })
            return {"metrics": metrics, "warnings": warnings, "complexity": "Unknown", "score": 0}

        ast_metrics, ast_warnings = self._analyze_ast(tree)
        metrics.update(ast_metrics)
        warnings += ast_warnings
        warnings += self._pattern_warnings(lines)

        return {
            "metrics": metrics,
            "warnings": warnings,
            "complexity": self._estimate_complexity(tree),
            "score": self._calculate_score(metrics, warnings),
        }

    def _basic_metrics(self, lines: list) -> dict:
        return {
            "line_count": len(lines),
            "blank_lines": sum(1 for l in lines if not l.strip()),
            "comment_lines": sum(1 for l in lines if l.strip().startswith('#')),
            "function_count": 0,
            "class_count": 0,
            "loop_count": 0,
            "conditional_count": 0,
            "import_count": 0,
        }

    def _analyze_ast(self, tree: ast.AST) -> tuple:
        metrics = {
            "function_count": 0,
            "class_count": 0,
            "loop_count": 0,
            "conditional_count": 0,
            "import_count": 0,
        }
        warnings = []
        warned_name = False

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                metrics["function_count"] += 1
                has_docstring = (
                    node.body
                    and isinstance(node.body[0], ast.Expr)
                    and isinstance(node.body[0].value, ast.Constant)
                    and isinstance(node.body[0].value.value, str)
                )
                if not has_docstring and node.name != '__init__':
                    warnings.append({
                        "type": "missing_docstring",
                        "severity": "low",
                        "message": f"Function '{node.name}' is missing a docstring",
                        "line": node.lineno,
                    })
                end = getattr(node, 'end_lineno', node.lineno)
                if end - node.lineno > 50:
                    warnings.append({
                        "type": "long_function",
                        "severity": "medium",
                        "message": f"Function '{node.name}' is {end - node.lineno} lines long — consider splitting it up",
                        "line": node.lineno,
                    })

            elif isinstance(node, ast.ClassDef):
                metrics["class_count"] += 1

            elif isinstance(node, (ast.For, ast.While, ast.AsyncFor)):
                metrics["loop_count"] += 1

            elif isinstance(node, ast.If):
                metrics["conditional_count"] += 1

            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                metrics["import_count"] += 1

            elif isinstance(node, ast.Name) and not warned_name:
                if len(node.id) == 1 and node.id not in ALLOWED_SINGLE_CHARS:
                    warnings.append({
                        "type": "poor_variable_name",
                        "severity": "low",
                        "message": f"Single-character variable '{node.id}' — use a descriptive name",
                        "line": getattr(node, 'lineno', None),
                    })
                    warned_name = True

        return metrics, warnings

    def _pattern_warnings(self, lines: list) -> list:
        warnings = []
        warned_print = warned_input = warned_todo = False

        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if stripped.startswith('#'):
                continue
            if not warned_print and re.search(r'\bprint\s*\(', stripped):
                warnings.append({
                    "type": "hardcoded_output",
                    "severity": "low",
                    "message": "print() used — consider returning values or using logging instead",
                    "line": i,
                })
                warned_print = True
            if not warned_input and re.search(r'\binput\s*\(', stripped):
                warnings.append({
                    "type": "hardcoded_input",
                    "severity": "medium",
                    "message": "input() used — consider parameterizing inputs for better testability",
                    "line": i,
                })
                warned_input = True
            if not warned_todo and re.search(r'\b(TODO|FIXME|HACK|XXX)\b', line, re.IGNORECASE):
                warnings.append({
                    "type": "todo_comment",
                    "severity": "low",
                    "message": "Unresolved TODO/FIXME comment",
                    "line": i,
                })
                warned_todo = True

        return warnings

    def _estimate_complexity(self, tree: ast.AST) -> str:
        max_depth = [0]

        def walk(node, depth):
            if isinstance(node, (ast.For, ast.While, ast.AsyncFor)):
                depth += 1
                max_depth[0] = max(max_depth[0], depth)
            for child in ast.iter_child_nodes(node):
                walk(child, depth)

        walk(tree, 0)
        d = max_depth[0]
        if d == 0:
            return "O(1)"
        if d == 1:
            return "O(n)"
        if d == 2:
            return "O(n²)"
        return f"O(n^{d})"
