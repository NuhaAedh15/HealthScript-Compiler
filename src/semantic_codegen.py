"""Token-based semantic checks and illustrative three-address code."""
from pathlib import Path
import sys
from scanner import healthscript_scanner
from parser import Parser


class SemanticCodeGenerator(Parser):
    """Reuse the syntax grammar; variables have global scope in this prototype."""

    def __init__(self):
        super().__init__([])
        self.symbol_table = {}
        self.semantic_errors = []
        self.tac = []
        self.temp_count = 0
        self.label_count = 0

    def error(self, line, message):
        self.semantic_errors.append(f"Semantic Error at line {line}: {message}")

    def temp(self):
        self.temp_count += 1
        # Prefix cannot occur in a HealthScript identifier.
        return f"%t{self.temp_count}"

    def label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    def emit(self, instruction):
        self.tac.append(instruction)

    def variable(self, name, line):
        if name not in self.symbol_table:
            self.error(line, f"Variable '{name}' used but not declared")
            return "unknown"
        return self.symbol_table[name]["type"]

    def assign(self, name, target, expr, line):
        kind, value = expr
        if target != "unknown" and kind != "unknown":
            if target != kind and not (target == "float" and kind == "int"):
                self.error(line, f"Cannot assign {kind} to {target} variable '{name}'")
        self.emit(f"{name} = {value}")

    def VarDecl(self):
        self.match("var")
        kind = self.current_token()[2]
        self.Type()
        _, line, name = self.current_token()
        self.match_type("IDENTIFIER")
        if name in self.symbol_table:
            self.error(line, f"Duplicate declaration of variable '{name}'")
        else:
            self.symbol_table[name] = {"type": kind, "scope": "global", "line": line}
        if self.current_token()[2] == "=":
            self.match("=")
            self.assign(name, kind, self.Expr(), line)
        self.match(";")

    def AssignStmt(self):
        _, line, name = self.current_token()
        self.match_type("IDENTIFIER")
        self.match("=")
        self.assign(name, self.variable(name, line), self.Expr(), line)
        self.match(";")

    def PrintStmt(self):
        self.match("print")
        _, value = self.Expr()
        self.match(";")
        self.emit(f"print {value}")

    def ReadStmt(self):
        self.match("read")
        _, line, name = self.current_token()
        self.match_type("IDENTIFIER")
        self.variable(name, line)
        self.match(";")
        self.emit(f"read {name}")

    def require_bool(self, expr, line):
        if expr[0] not in ("bool", "unknown"):
            self.error(line, "Condition requires a boolean expression")
        return expr[1]

    def IfStmt(self):
        _, line, _ = self.current_token()
        self.match("if")
        condition = self.require_bool(self.BoolExpr(), line)
        self.match("then")
        otherwise = self.label()
        self.emit(f"ifFalse {condition} goto {otherwise}")
        self.StmtList()
        if self.current_token()[2] == "else":
            end = self.label()
            self.emit(f"goto {end}")
            self.emit(f"{otherwise}:")
            self.match("else")
            self.StmtList()
            self.emit(f"{end}:")
        else:
            self.emit(f"{otherwise}:")
        self.match("finish")

    def WhileStmt(self):
        _, line, _ = self.current_token()
        self.match("while")
        beginning, end = self.label(), self.label()
        self.emit(f"{beginning}:")
        condition = self.require_bool(self.BoolExpr(), line)
        self.match("do")
        self.emit(f"ifFalse {condition} goto {end}")
        self.StmtList()
        self.match("finish")
        self.emit(f"goto {beginning}")
        self.emit(f"{end}:")

    def FuncDecl(self):
        raise NotImplementedError("Function declarations are syntax-only in this prototype")

    def FuncCall(self):
        raise NotImplementedError("Function calls are syntax-only in this prototype")

    def binary(self, left, op, right, line):
        lt, lv = left
        rt, rv = right
        numeric = ("int", "float")
        kind = "unknown"
        if "unknown" not in (lt, rt):
            if op in ("+", "-", "*", "/", "%", "^"):
                if lt not in numeric or rt not in numeric:
                    self.error(line, "Arithmetic requires numeric operands")
                else:
                    kind = "float" if "float" in (lt, rt) else "int"
                    if op in ("/", "%"):
                        try:
                            if float(rv) == 0:
                                self.error(line, "Division or remainder by zero")
                        except ValueError:
                            pass
            elif op in ("and", "or"):
                if lt != "bool" or rt != "bool":
                    self.error(line, "Logical operators require boolean operands")
                else:
                    kind = "bool"
            elif op in ("==", "!=", "<", ">", "<=", ">="):
                comparable = (lt in numeric and rt in numeric)
                if comparable or (op in ("==", "!=") and lt == rt):
                    kind = "bool"
                else:
                    self.error(line, "Incompatible comparison operands")
        result = self.temp()
        self.emit(f"{result} = {lv} {op} {rv}")
        return kind, result

    def chain(self, operand, operators):
        result = operand()
        while self.current_token()[2] in operators:
            _, line, op = self.current_token()
            self.match(op)
            result = self.binary(result, op, operand(), line)
        return result

    def Expr(self):
        return self.chain(self.Term, ("+", "-"))

    def Term(self):
        return self.chain(self.Power, ("*", "/", "%"))

    def Power(self):
        left = self.Unary()
        if self.current_token()[2] == "^":
            _, line, op = self.current_token()
            self.match(op)
            return self.binary(left, op, self.Power(), line)
        return left

    def Unary(self):
        _, line, op = self.current_token()
        if op in ("+", "-", "not"):
            self.match(op)
            kind, value = self.Unary()
            allowed = ("bool",) if op == "not" else ("int", "float")
            if kind != "unknown" and kind not in allowed:
                self.error(line, f"Invalid operand for '{op}'")
                kind = "unknown"
            # Preserve signed numeric literals for literal-zero checks.
            if op in ("+", "-") and kind in ("int", "float"):
                try:
                    float(value)
                    return kind, value if op == "+" else (value[1:] if value.startswith("-") else "-" + value)
                except ValueError:
                    pass
            result = self.temp()
            self.emit(f"{result} = {op} {value}")
            return kind, result
        return self.Factor()

    def Factor(self):
        token_type, line, value = self.current_token()
        if token_type == "IDENTIFIER":
            self.match_type(token_type)
            return self.variable(value, line), value
        if token_type in ("INTEGER", "FLOAT", "STRING"):
            self.match_type(token_type)
            return {"INTEGER": "int", "FLOAT": "float", "STRING": "string"}[token_type], value
        if value in ("true", "false"):
            self.match(value)
            return "bool", value
        if value == "(":
            self.match("(")
            result = self.Expr()
            self.match(")")
            return result
        raise SyntaxError(f"Syntax Error at line {line}: Unexpected token '{value}'")

    def BoolExpr(self):
        return self.chain(self.BoolTerm, ("or",))

    def BoolTerm(self):
        return self.chain(self.BoolFactor, ("and",))

    def BoolFactor(self):
        _, line, value = self.current_token()
        if value == "not":
            self.match("not")
            expr = self.BoolFactor()
            result = self.temp()
            self.emit(f"{result} = not {self.require_bool(expr, line)}")
            return ("bool" if expr[0] == "bool" else "unknown"), result
        left = self.Expr()
        _, line, op = self.current_token()
        if op in ("==", "!=", "<", ">", "<=", ">="):
            self.match(op)
            return self.binary(left, op, self.Expr(), line)
        return left

    def analyze(self, source_code):
        self.__init__()
        _, tokens, _, errors = healthscript_scanner(source_code)
        if errors:
            return self.symbol_table, errors, []
        try:
            Parser(tokens).Program()
            self.tokens = tokens
            self.Program()
        except (SyntaxError, NotImplementedError) as exc:
            self.semantic_errors.append(str(exc))
        return self.symbol_table, self.semantic_errors, [] if self.semantic_errors else self.tac


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "examples" / "test.txt"
    symbols, errors, tac = SemanticCodeGenerator().analyze(path.read_text(encoding="utf-8"))
    print("=== Phase 3: Semantic Analysis and Code Generation ===")
    print("--- Enhanced Symbol Table ---")
    for name, info in symbols.items():
        print(f"{name} | Type: {info['type']} | Scope: {info['scope']} | Declared at line: {info['line']}")
    print("--- Semantic Errors ---")
    if errors:
        print("\n".join(errors))
        print("Compilation stopped.")
        raise SystemExit(1)
    print("No semantic errors found.")
    print("--- Generated Three-Address Code (TAC) ---")
    print("\n".join(tac))
    print("End-to-end compilation completed successfully.")
