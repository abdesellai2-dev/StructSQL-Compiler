
from colorama import init, Fore, Style

from compiler.lexer.lexer import Lexer
from compiler.parser.parser import Parser
from compiler.semantic.analyzer import SemanticAnalyzer
from compiler.codegen.codegen import CodeGenerator


init(autoreset=True)


source = """
PROGRAMME TEST;

CREATE TABLE STUDENT (
    NAME String[20],
    AGE INTEGER
);

INSERT INTO STUDENT VALUES ('ALI', 20);
INSERT INTO STUDENT VALUES ('AHMED', 22);

SELECT * FROM STUDENT;

FIN
"""


print(Fore.CYAN + Style.BRIGHT)
print("=" * 45)
print("          STRUCTSQL COMPILER")
print("=" * 45)


print(Fore.BLUE + Style.BRIGHT + "\n[1] LEXER")

lexer = Lexer(source)
tokens = lexer.readalltokens()

if lexer.reporter.has_errors():
    print(Fore.RED + Style.BRIGHT + "LEXER FAILED")
    print(*lexer.reporter.table_of_errors, sep="\n")
    exit()

print(Fore.GREEN + "Lexer: SUCCESS")


print(Fore.BLUE + Style.BRIGHT + "\n[2] PARSER")

parser = Parser(tokens)
parser.parse()

if parser.reporter.has_errors():
    print(Fore.RED + Style.BRIGHT + "PARSER FAILED")
    print(*parser.reporter.table_of_errors, sep="\n")
    exit()

print(Fore.GREEN + "Parser: SUCCESS")


print(Fore.BLUE + Style.BRIGHT + "\n[3] SEMANTIC")

semantic = SemanticAnalyzer(tokens)
semantic.semantic_analysis()

if semantic.reporter.has_errors():
    print(Fore.RED + Style.BRIGHT + "SEMANTIC FAILED")
    print(*semantic.reporter.table_of_errors, sep="\n")
    exit()

print(Fore.GREEN + "Semantic: SUCCESS")


print(Fore.BLUE + Style.BRIGHT + "\n[4] CODEGEN")

codegen = CodeGenerator(tokens)
codegen.execute()

print(Fore.GREEN + "Codegen: SUCCESS")


print(Fore.CYAN + Style.BRIGHT + "\n" + "=" * 45)
print(Fore.GREEN + Style.BRIGHT + "     COMPILATION SUCCESSFUL")
print(Fore.CYAN + Style.BRIGHT + "=" * 45)
