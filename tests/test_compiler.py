import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from scanner import healthscript_scanner
from parser import Parser
from semantic_codegen import SemanticCodeGenerator


class CompilerTests(unittest.TestCase):
    def test_scanner_signs_and_boolean_keywords(self):
        _, tokens, symbols, errors = healthscript_scanner("x=5-3; TRUE")
        self.assertFalse(errors)
        self.assertEqual([t[2] for t in tokens], ["x", "=", "5", "-", "3", ";", "true"])
        self.assertNotIn("TRUE", symbols)

    def test_lexical_error(self):
        self.assertTrue(healthscript_scanner("start @ finish")[3])

    def test_trailing_tokens(self):
        _, tokens, _, _ = healthscript_scanner("start finish print 1;")
        with self.assertRaises(SyntaxError):
            Parser(tokens).Program()

    def test_example(self):
        source = (Path(__file__).resolve().parents[1] / "examples" / "test.txt").read_text()
        symbols, errors, tac = SemanticCodeGenerator().analyze(source)
        self.assertFalse(errors)
        self.assertEqual(symbols["x"]["type"], "int")
        self.assertEqual(tac, ["%t1 = 5 + 3", "x = %t1", "print x"])

    def test_precedence_and_compact_syntax(self):
        _, errors, tac = SemanticCodeGenerator().analyze("START var int x=5-3*2; PRINT x; FINISH")
        self.assertFalse(errors)
        self.assertEqual(tac, ["%t1 = 3 * 2", "%t2 = 5 - %t1", "x = %t2", "print x"])

    def test_strings_comments_and_boolean(self):
        _, errors, tac = SemanticCodeGenerator().analyze('start /* comment */ var bool b=TRUE; print "hello world;"; finish')
        self.assertFalse(errors)
        self.assertIn('print "hello world;"', tac)

    def test_semantic_errors(self):
        for body in ('var int x="text";', "x=1;", "var int x=5/0.0;", "var int x; var int x;", "print missing;"):
            with self.subTest(body=body):
                _, errors, tac = SemanticCodeGenerator().analyze("start " + body + " finish")
                self.assertTrue(errors)
                self.assertFalse(tac)

    def test_control_flow(self):
        _, errors, tac = SemanticCodeGenerator().analyze("start var int x=2; while x>0 do x=x-1; finish if x==0 then print x; else print 1; finish finish")
        self.assertFalse(errors)
        labels = {i[:-1] for i in tac if i.endswith(":")}
        targets = {i.split()[-1] for i in tac if "goto " in i}
        self.assertEqual(labels, targets)

    def test_unsupported_function_is_not_silent(self):
        _, errors, tac = SemanticCodeGenerator().analyze("start func void demo() finish finish")
        self.assertTrue(errors)
        self.assertFalse(tac)

    def test_syntax_errors_stop_codegen(self):
        _, errors, tac = SemanticCodeGenerator().analyze("start var int x=2 finish")
        self.assertTrue(errors)
        self.assertFalse(tac)


if __name__ == "__main__":
    unittest.main()
