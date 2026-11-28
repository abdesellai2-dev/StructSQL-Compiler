import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.append(str(ROOT))

from compiler.lexer.lexer import Lexer
from compiler.parser.parser import Parser

files = [ROOT / "tests" / "valid" / "01_university.sql"]
files += sorted((ROOT / "tests" / "invalid" / "syntax").glob("*.sql"))

for file in files:
    tokens = Lexer(file.read_text(encoding="utf-8")).readalltokens()
    p = Parser(tokens)
    print("==", file.name, "->", p.parse())
    for e in p.reporter.table_of_errors:
        print("   ", e)