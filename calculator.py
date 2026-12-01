import ast
import math
import operator


MAX_LENGTH = 256
MAX_NODES = 96
MAX_DEPTH = 24
MATH_SYMBOLS = str.maketrans({"×": "*", "÷": "/", "−": "-"})
OPERATIONS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: math.pow,
}


class ExpressionError(ValueError):
    """ошибка в выражении, которую можно показать пользователю"""


def evaluate(expression):
    """вычислить выражение и вернуть действительное число"""
    expression = expression.strip()
    if not expression:
        raise ExpressionError("Введите выражение")
    if len(expression) > MAX_LENGTH:
        raise ExpressionError(f"Допустимо не более {MAX_LENGTH} символов")
    if any(symbol in expression for symbol in ("#", "\n", "\r", "\\")):
        raise ExpressionError("Введите одно выражение без переносов и комментариев")

    text = expression.translate(MATH_SYMBOLS).replace("^", "**")
    try:
        tree = ast.parse(text, mode="eval")
    except SyntaxError:
        raise ExpressionError("Проверьте синтаксис выражения") from None
    if sum(1 for _ in ast.walk(tree)) > MAX_NODES:
        raise ExpressionError("Выражение слишком сложное")
    try:
        return _evaluate_node(tree.body)
    except ExpressionError:
        raise
    except ZeroDivisionError:
        raise ExpressionError("Нельзя делить на ноль") from None
    except OverflowError:
        raise ExpressionError("Число слишком велико") from None
    except ValueError:
        raise ExpressionError("Число вне области допустимых значений") from None


def _evaluate_node(node, depth=0):
    if depth > MAX_DEPTH:
        raise ExpressionError("Слишком много вложенных операций")

    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        value = float(node.value)
    elif isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        operand = _evaluate_node(node.operand, depth + 1)
        value = -operand if isinstance(node.op, ast.USub) else operand
    elif isinstance(node, ast.BinOp) and type(node.op) in OPERATIONS:
        left = _evaluate_node(node.left, depth + 1)
        right = _evaluate_node(node.right, depth + 1)
        value = OPERATIONS[type(node.op)](left, right)
    else:
        raise ExpressionError("В выражении есть неподдерживаемые операции")

    if not math.isfinite(value):
        raise ExpressionError("Число слишком велико")
    return value
