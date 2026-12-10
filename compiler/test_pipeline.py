
from compiler.lexer.lexer import Lexer
from compiler.parser.parser import Parser
from compiler.semantic.analyzer import SemanticAnalyzer
from compiler.codegen.codegen import CodeGenerator





source = """
PROGRAMME TEST;

CREATE TABLE RUNTIMEFAIL (
    NAME String[20],
    AGE INTEGER
);

FIN
"""




def show_errors(errors):
    for error in errors:
        print(error)


# =========================
# 1. LEXER
# =========================

print("\n========== LEXER ==========")

lexer = Lexer(source)
tokens = lexer.readalltokens()

if lexer.reporter.has_errors():
    show_errors(lexer.reporter.table_of_errors)
    print("\nPipeline stopped at Lexer.")
    exit()

print("Lexer: SUCCESS")


# =========================
# 2. PARSER
# =========================

print("\n========== PARSER ==========")

parser = Parser(tokens)
print("Parser result:", parser.parse())
print("Parser errors:", parser.reporter.table_of_errors)

if not parser.parse():
    show_errors(parser.reporter.table_of_errors)
    print("\nPipeline stopped at Parser.")
    exit()

print("Parser: SUCCESS")


# =========================
# 3. SEMANTIC ANALYZER
# =========================

print("\n========== SEMANTIC ==========")

semantic = SemanticAnalyzer(tokens)
errors = semantic.semantic_analysis()

if errors:
    show_errors(errors)
    print("\nPipeline stopped at Semantic Analyzer.")
    exit()

print("Semantic: SUCCESS")


# =========================
# 4. CODE GENERATOR
# =========================

print("\n========== CODEGEN ==========")

try:
    codegen = CodeGenerator(tokens)
    codegen.execute()
    print("Codegen: SUCCESS")

except Exception as error:
    print("Runtime Error:", error)
    exit()


# =========================
# FINISHED
# =========================

print("\n========== PIPELINE FINISHED ==========")
