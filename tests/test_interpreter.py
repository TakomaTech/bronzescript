import io
import sys
import unittest

from bronzescript.interpreter import BronzeScriptInterpreter, InterpreterError


class InterpreterTests(unittest.TestCase):
    def run_source(self, source: str) -> str:
        old_stdout = sys.stdout
        sys.stdout = io.StringIO()
        try:
            BronzeScriptInterpreter().run(source)
            return sys.stdout.getvalue().strip()
        finally:
            sys.stdout = old_stdout

    def test_arithmetic(self):
        output = self.run_source(
            'local x = 4\nlocal y = x * 2 + 3\nprintmsg > (y)\n'
        )
        self.assertEqual(output, '11')

    def test_boolean_and_or(self):
        output = self.run_source(
            'local a = true\nlocal b = false\nif a and not b -> (printmsg > ("ok"))\n'
        )
        self.assertEqual(output, 'ok')

    def test_if_else(self):
        output = self.run_source(
            'local x = 0\nif x == 0 -> (printmsg > ("zero")) else -> (printmsg > ("not zero"))\n'
        )
        self.assertEqual(output, 'zero')

    def test_while_loop(self):
        output = self.run_source(
            'local count = 0\nwhile count < 3 -> (\nprintmsg > (count)\ncount = count + 1\n)\n'
        )
        self.assertEqual(output, '0\n1\n2')

    def test_undefined_variable_errors(self):
        with self.assertRaises(InterpreterError):
            BronzeScriptInterpreter().run('local y = x + 1\n')


if __name__ == '__main__':
    unittest.main()
