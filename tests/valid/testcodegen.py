import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT))

from compiler.lexer.lexer import Lexer
from compiler.codegen.codegen import CodeGenerator

src = (ROOT / "tests" / "valid" / "01_university.sql").read_text(encoding="utf-8")
print(CodeGenerator(Lexer(src).readalltokens()).generate())