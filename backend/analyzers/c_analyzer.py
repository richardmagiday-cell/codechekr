import re
from .base import BaseAnalyzer

ALLOWED_SINGLE = {'i', 'j', 'k', 'n', 'x', 'y', 'z', 'c', 'p'}


class CAnalyzer(BaseAnalyzer):
    def analyze(self, code: str) -> dict:
        lines = code.splitlines()
        metrics = self._get_metrics(lines, code)
        warnings = self._get_warnings(lines, code)
        return {
            "metrics": metrics,
            "warnings": warnings,
            "complexity": self._estimate_complexity(code),
            "score": self._calculate_score(metrics, warnings),
        }

    def _get_metrics(self, lines: list, code: str) -> dict:
        blank = sum(1 for l in lines if not l.strip())
        comment = sum(
            1 for l in lines
            if l.strip().startswith('//') or l.strip().startswith('*') or l.strip().startswith('/*')
        )
        func_pattern = r'\b(?:int|void|char|float|double|long|short|unsigned|signed)\s+\w+\s*\([^)]*\)\s*\{'
        functions = len(re.findall(func_pattern, code))
        loops = len(re.findall(r'\b(?:for|while)\s*\(', code))
        conditionals = len(re.findall(r'\b(?:if|switch)\s*\(', code))
        includes = len(re.findall(r'^\s*#include', code, re.MULTILINE))
        return {
            "line_count": len(lines),
            "blank_lines": blank,
            "comment_lines": comment,
            "function_count": functions,
            "class_count": 0,
            "loop_count": loops,
            "conditional_count": conditionals,
            "import_count": includes,
        }

    def _get_warnings(self, lines: list, code: str) -> list:
        warnings = []
        clean = re.sub(r'//[^\n]*', '', code)
        clean = re.sub(r'/\*.*?\*/', '', clean, flags=re.DOTALL)

        for i, line in enumerate(lines, 1):
            if re.search(r'\bprintf\s*\(', line) and not line.strip().startswith('//'):
                warnings.append({
                    "type": "hardcoded_output",
                    "severity": "low",
                    "message": "printf found — consider using a logging mechanism for production code",
                    "line": i,
                })
                break

        for i, line in enumerate(lines, 1):
            if re.search(r'\bscanf\s*\(', line) and not line.strip().startswith('//'):
                warnings.append({
                    "type": "hardcoded_input",
                    "severity": "medium",
                    "message": "scanf found — consider parameterizing inputs for better testability",
                    "line": i,
                })
                break

        for i, line in enumerate(lines, 1):
            if re.search(r'\bgets\s*\(', line):
                warnings.append({
                    "type": "dangerous_function",
                    "severity": "high",
                    "message": "gets() is unsafe — use fgets() instead to prevent buffer overflow",
                    "line": i,
                })
                break

        mallocs = len(re.findall(r'\bmalloc\s*\(', clean))
        frees = len(re.findall(r'\bfree\s*\(', clean))
        if mallocs > 0 and frees == 0:
            warnings.append({
                "type": "memory_leak",
                "severity": "high",
                "message": "malloc() used without free() — potential memory leak",
                "line": None,
            })
        elif mallocs > frees:
            warnings.append({
                "type": "potential_memory_leak",
                "severity": "medium",
                "message": f"More malloc() calls ({mallocs}) than free() calls ({frees}) — check for memory leaks",
                "line": None,
            })

        global_clean = re.sub(r'\{[^{}]*\}', '{}', clean)
        if re.search(r'^(?:int|char|float|double|long)\s+\w+\s*(?:=|;)', global_clean, re.MULTILINE):
            warnings.append({
                "type": "global_variable",
                "severity": "medium",
                "message": "Global variable found — prefer passing data through function parameters",
                "line": None,
            })

        for i, line in enumerate(lines, 1):
            s = line.strip()
            if not s.startswith('//') and not s.startswith('*') and not s.startswith('#define'):
                if re.search(r'(?<!\w)\d{2,}(?!\w)', s):
                    warnings.append({
                        "type": "magic_number",
                        "severity": "low",
                        "message": "Magic number found — consider using a named constant (#define or const)",
                        "line": i,
                    })
                    break

        for i, line in enumerate(lines, 1):
            s = line.strip()
            if not s.startswith('//') and not s.startswith('*'):
                m = re.search(r'\b(?:int|char|float|double)\s+([a-z])\b', s)
                if m and m.group(1) not in ALLOWED_SINGLE:
                    warnings.append({
                        "type": "poor_variable_name",
                        "severity": "low",
                        "message": f"Single-character variable '{m.group(1)}' — use a descriptive name",
                        "line": i,
                    })
                    break

        return warnings

    def _estimate_complexity(self, code: str) -> str:
        clean = re.sub(r'//[^\n]*', '', code)
        clean = re.sub(r'/\*.*?\*/', '', clean, flags=re.DOTALL)
        clean = re.sub(r'"[^"]*"', '""', clean)

        tokens = re.split(r'(\bfor\b|\bwhile\b|\{|\})', clean)
        depth = 0
        loop_stack = []
        max_nested = 0

        for tok in tokens:
            tok = tok.strip()
            if tok in ('for', 'while'):
                loop_stack.append(depth)
                max_nested = max(max_nested, len(loop_stack))
            elif tok == '{':
                depth += 1
            elif tok == '}':
                depth -= 1
                while loop_stack and loop_stack[-1] >= depth:
                    loop_stack.pop()

        if max_nested == 0:
            return "O(1)"
        if max_nested == 1:
            return "O(n)"
        if max_nested == 2:
            return "O(n²)"
        return f"O(n^{max_nested})"
