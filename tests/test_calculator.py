import math
import unittest

from calculator import ExpressionError, evaluate


class CalculatorTests(unittest.TestCase):
    def test_operator_precedence(self):
        self.assertEqual(evaluate("2+3*4"), 14)

    def test_parentheses_and_symbols(self):
        self.assertEqual(evaluate("(7−3)×6÷2"), 12)

    def test_unary_sign_and_power(self):
        self.assertEqual(evaluate("-2^2"), -4)
        self.assertEqual(evaluate("2^3^2"), 512)

    def test_logarithms_and_root(self):
        self.assertAlmostEqual(evaluate("sqrt(81)+log(100)+ln(e)"), 12)

    def test_degrees(self):
        self.assertAlmostEqual(evaluate("sin(30)", "DEG"), 0.5)

    def test_radians_and_constant(self):
        self.assertAlmostEqual(evaluate("sin(π/2)", "RAD"), 1)

    def test_absolute_value_and_decimal(self):
        self.assertAlmostEqual(evaluate("abs(-3.25)"), 3.25)

    def test_division_by_zero(self):
        with self.assertRaisesRegex(ExpressionError, "делить на ноль"):
            evaluate("1/(2-2)")

    def test_domain_errors(self):
        for expression in ("sqrt(-1)", "log(0)", "ln(-5)", "(-4)^0.5"):
            with self.subTest(expression=expression):
                with self.assertRaisesRegex(ExpressionError, "допустимых значений"):
                    evaluate(expression)

    def test_tangent_at_ninety_degrees(self):
        with self.assertRaisesRegex(ExpressionError, "Тангенс"):
            evaluate("tan(90)", "DEG")

    def test_empty_and_malformed_input(self):
        for expression in ("", "(", "1+", "sqrt("):
            with self.subTest(expression=expression):
                with self.assertRaises(ExpressionError):
                    evaluate(expression)

    def test_unsupported_python_constructs(self):
        for expression in ("pi.real", "[1, 2]", "True", "sorted(1)", "sin(1, 2)"):
            with self.subTest(expression=expression):
                with self.assertRaises(ExpressionError):
                    evaluate(expression)

    def test_large_numbers_and_long_expressions(self):
        for expression in ("1e309", "10^1000", "1+" * 150 + "1"):
            with self.subTest(expression=expression):
                with self.assertRaises(ExpressionError):
                    evaluate(expression)

    def test_pi_and_e(self):
        self.assertAlmostEqual(evaluate("pi+e"), math.pi + math.e)


if __name__ == "__main__":
    unittest.main()
