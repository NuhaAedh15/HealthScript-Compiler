# HealthScript Compiler

A healthcare-inspired programming language and compiler front-end developed in Python, featuring lexical analysis, recursive-descent parsing, semantic analysis, and intermediate code generation.

## Overview

HealthScript is a custom programming language developed as an academic compiler design project. It demonstrates the fundamental stages of compilation, from source code tokenization to Three-Address Code (TAC) generation.

## Features

- Lexical analysis using regular expressions
- LL(1) recursive-descent parsing
- Syntax error detection
- Semantic analysis and type checking
- Symbol table management
- Three-Address Code (TAC) generation
- Lexical and semantic error reporting

## Compiler Architecture

```mermaid
flowchart TD
    A[HealthScript Source Code] --> B[Lexical Analysis]
    B --> C[Token Stream]
    C --> D[Syntax Analysis]
    D --> E[Parse Tree]
    D --> F[Semantic Analysis and Code Generation]
    F --> G[Enhanced Symbol Table]
    F --> H[Three-Address Code]
```

## Technologies

- Python 3
- Regular Expressions
- Context-Free Grammars
- LL(1) Parsing
- Recursive Descent Parsing
- Intermediate Code Generation

## Project Structure

```text
HealthScript-Compiler/
├── src/
│   ├── scanner.py
│   ├── parser.py
│   └── semantic_codegen.py
├── examples/
│   └── test.txt
├── tests/
│   └── test_compiler.py
├── docs/
│   ├── COMPILERPROJECT.pdf
│   ├── Phase-1-Lexical-Analysis.pdf
│   ├── Phase-2-Syntax-Analysis.pdf
│   └── Phase-3-Semantic-Analysis.pdf
├── README.md
└── .gitignore
```

## Compiler Phases

### Phase 1 — Lexical Analysis

Identifies keywords, identifiers, operators, literals, and delimiters while detecting lexical errors.

### Phase 2 — Syntax Analysis

Uses recursive-descent parsing to validate program structure against the HealthScript grammar and display a parse tree.

### Phase 3 — Semantic Analysis and Code Generation

Checks declarations and expression types using the token stream, manages a global symbol table, and emits illustrative three-address code for assignments, I/O, conditionals and loops. Invalid input stops code generation.

## Example Program

```text
start
var int x;
x = 5 + 3;
print x;
finish
```

### Expected example results

| Compiler Stage | Result |
|---|---|
| Lexical Analysis | 15 lexemes identified |
| Syntax Analysis | Parsing successful |
| Semantic Analysis | No semantic errors |
| Symbol Table | Generated successfully |
| Intermediate Code | Generated successfully |

### Generated Three-Address Code

```text
%t1 = 5 + 3
x = %t1
print x
```

### Enhanced Symbol Table

| Identifier | Type | Scope |
|---|---|---|
| x | int | global |

## How to Run

Requires Python 3. No external Python packages are required.

Clone the repository:

```bash
git clone https://github.com/NuhaAedh15/HealthScript-Compiler.git
cd HealthScript-Compiler
```

Run each compiler phase:

```bash
python3 src/scanner.py
python3 src/parser.py
python3 src/semantic_codegen.py
```

To experiment with a different program, edit `examples/test.txt` or pass a source file to any phase, for example `python3 src/semantic_codegen.py examples/test.txt`.

## Tests

Run the standard-library regression suite from the repository root:

```bash
python3 -m unittest discover -s tests -v
```

The tests cover tokenization, trailing syntax, arithmetic precedence, case-insensitive keywords, type checking, undeclared variables, control-flow labels and invalid input.

## Documentation

- [Complete Project Report](docs/COMPILERPROJECT.pdf)
- [Phase 1 — Lexical Analysis](docs/Phase-1-Lexical-Analysis.pdf)
- [Phase 2 — Syntax Analysis](docs/Phase-2-Syntax-Analysis.pdf)
- [Phase 3 — Semantic Analysis](docs/Phase-3-Semantic-Analysis.pdf)

## Project Status

Educational compiler front-end, not a production compiler or a clinical decision system. The parser recognizes function declarations and calls, but semantic analysis and code generation for functions are not implemented. Variable scope is global; the TAC is illustrative and is not executed. Boolean expressions use eager evaluation, and numeric checks are limited to static types and literal zero divisors. Other language constructs require further testing. The reports describe the original coursework; the implementation has since received maintenance fixes.

## Academic Context

Developed as a Computer Science compiler design course project.
