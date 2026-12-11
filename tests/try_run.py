import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))

from compiler.lexer.lexer import Lexer
from compiler.codegen.codegen import CodeGenerator
from runtime.executor import run_program

src = (ROOT / "tests" / "valid" / "01_university.sql").read_text(encoding="utf-8")
code = CodeGenerator(Lexer(src).readalltokens()).generate()
print(run_program(code))