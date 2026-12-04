import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT))

from compiler.lexer.tokens import Token
from compiler.parser.ast_nodes import TOKEN_TO_TYPE, Attribute, CreateStatement, InsertStatement, Condition, SelectStatement

t = Token("IDENTIFIER", "Etudiant", 2, 14)

a1 = Attribute(Token("IDENTIFIER", "id", 3, 5), "INTEGER", None)
a2 = Attribute(Token("IDENTIFIER", "nom", 4, 5), "STRING", 20)
c = CreateStatement(t, [a1, a2])
print(c.table_token.value, c.table_token.line, c.table_token.column)
print([(a.name_token.value, a.type, a.size) for a in c.attributes])
print(TOKEN_TO_TYPE["REAL_NUMBER"], TOKEN_TO_TYPE["TYPE_STRING"])

v = Token("INTEGER_NUMBER", "21", 5, 30)
ins = InsertStatement(t, [v])
print(ins.table_token.value, [x.value for x in ins.value_tokens])

cond = Condition(Token("IDENTIFIER", "age", 6, 25), Token("GREATER_THAN", ">", 6, 29), v)
sel = SelectStatement(False, [Token("IDENTIFIER", "id", 6, 8)], t, cond)
print(sel.star, [x.value for x in sel.column_tokens], sel.table_token.value, sel.condition.operator_token.value)