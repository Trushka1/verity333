import ast
import math
import operator


MAX_LENGTH = 256
MAX_NODES = 96
MAX_DEPTH = 24
MATH_SYMBOLS = str.maketrans({"×": "*", "÷": "/", "−": "-", "π": "pi"})
OPERATIONS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: math.pow,
}
CONSTANTS = {"pi": math.pi, "e": math.e}
FUNCTIONS = {"sqrt": math.sqrt, "ln": math.log, "log": math.log10, "abs": abs}
TRIG_FUNCTIONS = {"sin": math.sin, "cos": math.cos, "tan": math.tan}


class ExpressionError(ValueError):
    """ошибка в выражении, которую можно показать пользователю"""


def evaluate(expression, angle_mode="DEG"):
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
        return _evaluate_node(tree.body, angle_mode)
    except ExpressionError:
        raise
    except ZeroDivisionError:
        raise ExpressionError("Нельзя делить на ноль") from None
    except OverflowError:
        raise ExpressionError("Число слишком велико") from None
    except ValueError:
        raise ExpressionError("Число вне области допустимых значений") from None


def _call_function(node, angle_mode, depth):
    if not isinstance(node.func, ast.Name) or node.keywords or len(node.args) != 1:
        raise ExpressionError("Введите функцию с одним аргументом")

    name = node.func.id
    if name not in FUNCTIONS and name not in TRIG_FUNCTIONS:
        raise ExpressionError(f"Неизвестная функция: {name}")
    value = _evaluate_node(node.args[0], angle_mode, depth + 1)
    if name in FUNCTIONS:
        return FUNCTIONS[name](value)

    radians = math.radians(value) if angle_mode == "DEG" else value
    if name == "tan" and abs(math.cos(radians)) < 1e-14:
        raise ExpressionError("Тангенс этого угла не определён")
    return TRIG_FUNCTIONS[name](radians)


def _evaluate_node(node, angle_mode, depth=0):
    if depth > MAX_DEPTH:
        raise ExpressionError("Слишком много вложенных операций")

    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        value = float(node.value)
    elif isinstance(node, ast.Name) and node.id in CONSTANTS:
        value = CONSTANTS[node.id]
    elif isinstance(node, ast.Call):
        value = _call_function(node, angle_mode, depth)
    elif isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        operand = _evaluate_node(node.operand, angle_mode, depth + 1)
        value = -operand if isinstance(node.op, ast.USub) else operand
    elif isinstance(node, ast.BinOp) and type(node.op) in OPERATIONS:
        left = _evaluate_node(node.left, angle_mode, depth + 1)
        right = _evaluate_node(node.right, angle_mode, depth + 1)
        value = OPERATIONS[type(node.op)](left, right)
    else:
        raise ExpressionError("В выражении есть неподдерживаемые операции")

    if not math.isfinite(value):
        raise ExpressionError("Число слишком велико")
    return value
