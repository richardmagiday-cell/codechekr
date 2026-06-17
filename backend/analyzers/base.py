class BaseAnalyzer:
    def analyze(self, code: str) -> dict:
        raise NotImplementedError

    def _calculate_score(self, metrics: dict, warnings: list) -> int:
        score = 100
        deductions = {"low": 2, "medium": 5, "high": 10}
        for w in warnings:
            score -= deductions.get(w["severity"], 2)

        total = metrics.get("line_count", 1)
        comments = metrics.get("comment_lines", 0)
        if total > 10 and comments / total < 0.05:
            score -= 10

        return max(0, min(100, score))
