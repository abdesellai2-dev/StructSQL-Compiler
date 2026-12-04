
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from compiler.semantic.symbol_table import SymbolTable


st = SymbolTable()
attrs = [
    {"name": "id", "type": "INTEGER", "size": None},
    {"name": "nom", "type": "STRING", "size": 20},
    {"name": "age", "type": "INTEGER", "size": None},
    {"name": "moyenne", "type": "REAL", "size": None},
]
print(st.table_exists("Etudiant"))
print(st.Ajout_table("Etudiant", attrs))
print(st.table_exists("Etudiant"))
print(st.table_exists("etudiant"))
print(st.Ajout_table("Etudiant", attrs))
print(st.column_exists("Etudiant", "nom"))
print(st.column_exists("Etudiant", "xyz"))
print(st.column_exists("Prof", "nom"))
print(st.get_column("Etudiant", "nom"))
print(st.get_column("Etudiant", "xyz"))
print(st.get_table("Prof"))