
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from compiler.semantic.symbol_table import SymbolTable


def test_add_table():
    symbols = SymbolTable()

    attributes = [
        {"name": "id", "type": "INTEGER", "size": None},
        {"name": "moyenne", "type": "REAL", "size": None},
        {"name": "nom", "type": "STRING", "size": 20}
    ]

    assert symbols.Ajout_table("Etudiant", attributes) == True
    assert symbols.Ajout_table("Etudiant", attributes) == False


def test_table_exists():
    symbols = SymbolTable()

    attributes = [
        {"name": "id", "type": "INTEGER", "size": None}
    ]

    symbols.Ajout_table("Etudiant", attributes)

    assert symbols.table_exists("Etudiant") == True
    assert symbols.table_exists("Professeur") == False


def test_get_table():
    symbols = SymbolTable()

    attributes = [
        {"name": "id", "type": "INTEGER", "size": None},
        {"name": "nom", "type": "STRING", "size": 20}
    ]

    symbols.Ajout_table("Etudiant", attributes)

    assert symbols.get_table("Etudiant") == attributes
    assert symbols.get_table("Professeur") == None


def test_column_exists():
    symbols = SymbolTable()

    attributes = [
        {"name": "id", "type": "INTEGER", "size": None},
        {"name": "moyenne", "type": "REAL", "size": None},
        {"name": "nom", "type": "STRING", "size": 20}
    ]

    symbols.Ajout_table("Etudiant", attributes)

    assert symbols.column_exists("Etudiant", "id") == True
    assert symbols.column_exists("Etudiant", "moyenne") == True
    assert symbols.column_exists("Etudiant", "nom") == True

    assert symbols.column_exists("Etudiant", "age") == False
    assert symbols.column_exists("Professeur", "id") == False


def test_get_column():
    symbols = SymbolTable()

    attributes = [
        {"name": "id", "type": "INTEGER", "size": None},
        {"name": "moyenne", "type": "REAL", "size": None},
        {"name": "nom", "type": "STRING", "size": 20}
    ]

    symbols.Ajout_table("Etudiant", attributes)

    assert symbols.get_column("Etudiant", "id") == {
        "name": "id",
        "type": "INTEGER",
        "size": None
    }

    assert symbols.get_column("Etudiant", "nom") == {
        "name": "nom",
        "type": "STRING",
        "size": 20
    }

    assert symbols.get_column("Etudiant", "age") == None
    assert symbols.get_column("Professeur", "id") == None


def test_multiple_tables():
    symbols = SymbolTable()

    etudiant = [
        {"name": "id", "type": "INTEGER", "size": None}
    ]

    professeur = [
        {"name": "nom", "type": "STRING", "size": 30}
    ]

    assert symbols.Ajout_table("Etudiant", etudiant) == True
    assert symbols.Ajout_table("Professeur", professeur) == True

    assert symbols.table_exists("Etudiant") == True
    assert symbols.table_exists("Professeur") == True

    assert symbols.get_column("Etudiant", "id")["type"] == "INTEGER"
    assert symbols.get_column("Professeur", "nom")["size"] == 30


def test_empty_symbol_table():
    symbols = SymbolTable()

    assert symbols.table_exists("Etudiant") == False
    assert symbols.get_table("Etudiant") == None
    assert symbols.column_exists("Etudiant", "id") == False
    assert symbols.get_column("Etudiant", "id") == None
