
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from compiler.lexer.lexer import Lexer
from compiler.semantic.analyzer import SemanticAnalyzer


def run_test(name, instructions, expected):
    source = f"""
    PROGRAMME Test;

    {instructions}

    FIN
    """

    lexer = Lexer(source)
    tokens = lexer.readalltokens()

    analyzer = SemanticAnalyzer(tokens)
    errors = analyzer.semantic_analysis()

    result = len(errors) == 0

    if result == expected:
        status = "PASS"
    else:
        status = "FAIL"

    print("\n" + "=" * 65)
    print(f"{status} | {name}")
    print(f"Expected: {expected}")
    print(f"Actual:   {result}")

    if errors:
        print("\nSemantic Errors:")
        for error in errors:
            print(error)

    print("\nSymbol Table:")
    print(analyzer.symbol_table)

    return result == expected


# Common table declaration

create_etudiant = """
CREATE TABLE Etudiant (
    id INTEGER,
    nom String[10],
    moyenne REAL
);
"""


# All semantic tests

tests = [

    # ==========================================
    # 1. VALID PROGRAMS
    # ==========================================

    (
        "Valid CREATE TABLE",
        create_etudiant,
        True
    ),

    (
        "Valid INSERT with correct types",
        create_etudiant + """
        INSERT INTO Etudiant VALUES (1, 'Ahmed', 15.5);
        """,
        True
    ),

    (
        "Valid SELECT *",
        create_etudiant + """
        SELECT * FROM Etudiant;
        """,
        True
    ),

    (
        "Valid SELECT specific columns",
        create_etudiant + """
        SELECT id, nom FROM Etudiant;
        """,
        True
    ),

    (
        "Valid WHERE with INTEGER",
        create_etudiant + """
        SELECT * FROM Etudiant WHERE id = 1;
        """,
        True
    ),

    (
        "Valid WHERE with STRING equality",
        create_etudiant + """
        SELECT * FROM Etudiant WHERE nom = 'Ahmed';
        """,
        True
    ),

    (
        "Valid WHERE with STRING different",
        create_etudiant + """
        SELECT * FROM Etudiant WHERE nom != 'Ahmed';
        """,
        True
    ),

    (
        "Valid multiple tables",
        """
        CREATE TABLE Etudiant (
            id INTEGER,
            nom String[10]
        );

        CREATE TABLE Module (
            code INTEGER,
            titre String[20]
        );
        """,
        True
    ),

    # ==========================================
    # 2. CREATE TABLE ERRORS
    # ==========================================

    (
        "Duplicate table declaration",
        create_etudiant + """
        CREATE TABLE Etudiant (
            code INTEGER
        );
        """,
        False
    ),

    (
        "Duplicate column declaration",
        """
        CREATE TABLE Etudiant (
            id INTEGER,
            id REAL
        );
        """,
        False
    ),

    (
        "Invalid STRING size",
        """
        CREATE TABLE Etudiant (
            nom String[0]
        );
        """,
        False
    ),

    # ==========================================
    # 3. INSERT ERRORS
    # ==========================================

    (
        "INSERT into undeclared table",
        """
        INSERT INTO Etudiant VALUES (1, 'Ahmed', 15.5);
        """,
        False
    ),

    (
        "INSERT with too few values",
        create_etudiant + """
        INSERT INTO Etudiant VALUES (1, 'Ahmed');
        """,
        False
    ),

    (
        "INSERT with too many values",
        create_etudiant + """
        INSERT INTO Etudiant VALUES (1, 'Ahmed', 15.5, 20);
        """,
        False
    ),

    (
        "INSERT with INTEGER instead of REAL",
        create_etudiant + """
        INSERT INTO Etudiant VALUES (1, 'Ahmed', 15);
        """,
        False
    ),

    (
        "INSERT with STRING instead of INTEGER",
        create_etudiant + """
        INSERT INTO Etudiant VALUES ('abc', 'Ahmed', 15.5);
        """,
        False
    ),

    (
        "INSERT with REAL instead of INTEGER",
        create_etudiant + """
        INSERT INTO Etudiant VALUES (1.5, 'Ahmed', 15.5);
        """,
        False
    ),

    (
        "INSERT with STRING exceeding size",
        create_etudiant + """
        INSERT INTO Etudiant VALUES (1, 'MohamedAhmed', 15.5);
        """,
        False
    ),

    # ==========================================
    # 4. SELECT ERRORS
    # ==========================================

    (
        "SELECT from undeclared table",
        """
        SELECT * FROM Etudiant;
        """,
        False
    ),

    (
        "SELECT undeclared column",
        create_etudiant + """
        SELECT age FROM Etudiant;
        """,
        False
    ),

    (
        "SELECT multiple columns with one invalid",
        create_etudiant + """
        SELECT id, age FROM Etudiant;
        """,
        False
    ),

    # ==========================================
    # 5. WHERE ERRORS
    # ==========================================

    (
        "WHERE with undeclared column",
        create_etudiant + """
        SELECT * FROM Etudiant WHERE age = 20;
        """,
        False
    ),

    (
        "WHERE with wrong value type",
        create_etudiant + """
        SELECT * FROM Etudiant WHERE id = 'Ahmed';
        """,
        False
    ),

    (
        "WHERE STRING with LESS THAN",
        create_etudiant + """
        SELECT * FROM Etudiant WHERE nom < 'Ahmed';
        """,
        False
    ),

    (
        "WHERE STRING with GREATER THAN",
        create_etudiant + """
        SELECT * FROM Etudiant WHERE nom > 'Ahmed';
        """,
        False
    ),

    # ==========================================
    # 6. DECLARATION ORDER
    # ==========================================

    (
        "INSERT before CREATE TABLE",
        """
        INSERT INTO Etudiant VALUES (1, 'Ahmed', 15.5);

        CREATE TABLE Etudiant (
            id INTEGER,
            nom String[10],
            moyenne REAL
        );
        """,
        False
    ),

    (
        "SELECT before CREATE TABLE",
        """
        SELECT * FROM Etudiant;

        CREATE TABLE Etudiant (
            id INTEGER,
            nom String[10],
            moyenne REAL
        );
        """,
        False
    ),
]


# ==========================================
# RUN ALL TESTS
# ==========================================

print("\nSEMANTIC ANALYSIS - TEST SUITE")
print("=" * 65)

passed = 0
failed = 0

for name, instructions, expected in tests:

    try:
        success = run_test(name, instructions, expected)

        if success:
            passed += 1
        else:
            failed += 1

    except Exception as error:
        failed += 1
        print("\n" + "=" * 65)
        print(f"ERROR | {name}")
        print(type(error).__name__, ":", error)


# ==========================================
# FINAL SUMMARY
# ==========================================

total = len(tests)

print("\n\n" + "=" * 65)
print("FINAL TEST SUMMARY")
print("=" * 65)

print(f"Total tests : {total}")
print(f"Passed      : {passed}")
print(f"Failed      : {failed}")

if failed == 0:
    print("\nALL TESTS PASSED!")
else:
    print("\nSOME TESTS FAILED!")
