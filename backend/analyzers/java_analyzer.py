import re
from .base import BaseAnalyzer

ALLOWED_SINGLE = {'i', 'j', 'k', 'n', 'x', 'y', 'z', 'e', 'f'}


class JavaAnalyzer(BaseAnalyzer):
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
        methods = len(re.findall(
            r'\b(?:public|private|protected)\b[^(;\n{]*\b\w+\s*\([^)]*\)\s*(?:throws\s+[\w,\s]+)?\s*[{;]',
            code,
        ))
        classes = len(re.findall(r'\b(?:class|interface|enum)\s+\w+', code))
        loops = len(re.findall(r'\b(?:for|while)\s*\(', code))
        conditionals = len(re.findall(r'\b(?:if|switch)\s*\(', code))
        imports = len(re.findall(r'^import\s+', code, re.MULTILINE))
        return {
            "line_count": len(lines),
            "blank_lines": blank,
            "comment_lines": comment,
            "function_count": methods,
            "class_count": classes,
            "loop_count": loops,
            "conditional_count": conditionals,
            "import_count": imports,
        }

    def _get_warnings(self, lines: list, code: str) -> list:
        warnings = []

        for i, line in enumerate(lines, 1):
            if re.search(r'System\.out\.print', line) and not line.strip().startswith('//'):
                warnings.append({
                    "type": "hardcoded_output",
                    "severity": "low",
                    "message": "System.out.println found — consider using a logger (java.util.logging or SLF4J)",
                    "line": i,
                })
                break

        for i, line in enumerate(lines, 1):
            if 'Scanner' in line and 'System.in' in line:
                warnings.append({
                    "type": "hardcoded_input",
                    "severity": "medium",
                    "message": "Scanner(System.in) found — consider parameterizing inputs for testability",
                    "line": i,
                })
                break

        for i, line in enumerate(lines, 1):
            s = line.strip()
            if not s.startswith('//') and not s.startswith('*'):
                if re.search(r'(?<!\w)\d{2,}(?!\w)', s):
                    warnings.append({
                        "type": "magic_number",
                        "severity": "low",
                        "message": "Magic number found — consider using a named constant",
                        "line": i,
                    })
                    break

        for i, line in enumerate(lines, 1):
            if re.search(r'catch\s*\(\s*Exception\s+\w+', line):
                warnings.append({
                    "type": "broad_exception",
                    "severity": "medium",
                    "message": "Catching broad Exception — catch specific exception types instead",
                    "line": i,
                })
                break

        public_methods = [
            (i + 1, l) for i, l in enumerate(lines)
            if re.search(r'\bpublic\b[^(;\n]*\b\w+\s*\(', l) and 'class' not in l
        ]
        for line_no, _ in public_methods[:1]:
            prev = [l.strip() for l in lines[:line_no - 1] if l.strip()]
            if not any(p.startswith('/*') or p.startswith('*') or p.endswith('*/') for p in prev[-4:]):
                warnings.append({
                    "type": "missing_javadoc",
                    "severity": "low",
                    "message": "Public method missing Javadoc comment",
                    "line": line_no,
                })
                break

        for i, line in enumerate(lines, 1):
            s = line.strip()
            if not s.startswith('//') and not s.startswith('*'):
                m = re.search(r'\b(?:int|char|float|double|String)\s+([a-z])\b', s)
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
