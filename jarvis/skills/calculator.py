"""Arithmetic skill with a safe AST-based evaluator (no eval())."""

from __future__ import annotations

import ast
import operator
import re

from jarvis.skills.base import Skill

_BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}

# An expression made only of numbers, arithmetic operators, and parens.
_EXPR_RE = re.compile(r"^[\d\s+\-*/%().^]+$")
_PREFIXES = ("calculate", "compute", "what is", "what's", "calc")


def safe_eval(expression: str) -> float:
    """Evaluate an arithmetic expression without executing arbitrary code.

    Supports + - * / // % ** and parentheses. Raises ValueError on anything
    else (names, calls, attributes, subscripts, ...).
    """
    tree = ast.parse(expression, mode="eval")

    def _eval(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
            return _BIN_OPS[type(node.op)](_eval(node.left), _eval(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
            return _UNARY_OPS[type(node.op)](_eval(node.operand))
        raise ValueError(f"Unsupported expression element: {ast.dump(node)}")

    return _eval(tree)


class CalculatorSkill(Skill):
    name = "calculator"
    description = "Evaluate arithmetic ('what is 12 * (3 + 4)', '2^10')."

    def _extract_expression(self, text: str) -> str | None:
        stripped = text.strip().rstrip("?").strip()
        for prefix in _PREFIXES:
            if stripped.startswith(prefix):
                stripped = stripped[len(prefix):].strip()
                break
        if _EXPR_RE.match(stripped) and any(ch.isdigit() for ch in stripped):
            # Treat ^ as exponentiation, the way people type it.
            return stripped.replace("^", "**")
        return None

    def can_handle(self, text: str) -> bool:
        return self._extract_expression(text) is not None

    def handle(self, text: str) -> str:
        expression = self._extract_expression(text)
        assert expression is not None
        try:
            result = safe_eval(expression)
        except ZeroDivisionError:
            return "That divides by zero — no can do."
        except (ValueError, SyntaxError):
            return "I couldn't parse that as an arithmetic expression."
        if isinstance(result, float) and result.is_integer():
            result = int(result)
        return f"{expression.replace('**', '^')} = {result}"
