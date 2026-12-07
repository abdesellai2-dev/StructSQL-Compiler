
from compiler.semantic.symbol_table import SymbolTable
from compiler.errors.errors import compilererror, errorreporter

from compiler.parser.ast_nodes import (
    TOKEN_TO_TYPE,
    CreateStatement,
    InsertStatement,
    SelectStatement
)


class SemanticAnalyzer:

    def __init__(self, program):
        self.program = program
        self.symbols = SymbolTable()
        self.reporter = errorreporter()

    def add_error(self, line, column, message):
        error = compilererror(
            "SEMANTIC",
            line,
            column,
            message
        )

        self.reporter.add(error)

    def analyze(self):

        for statement in self.program.statements:

            if isinstance(statement, CreateStatement): #fonction intégre sur python pour voir si il a une instance de cette classe
                self.check_create(statement)

            elif isinstance(statement, InsertStatement):
                self.check_insert(statement)

            elif isinstance(statement, SelectStatement):
                self.check_select(statement)

        return not self.reporter.has_errors()

    # CREATE
    def check_create(self, statement):

        table_name = statement.table_token.value

        # Vérifier si la table existe deja
        if self.symbols.table_exists(table_name):
            token = statement.table_token

            self.add_error(
                token.line,
                token.column,
                f"Table '{table_name}' already exists"
            )

            return
        #sinon (table n'existe pas)
        attributes = []
        column_names = []

        for attribute in statement.attributes:

            column_name = attribute.name_token.value

            # Vérifier les colonnes dupliques
            if column_name in column_names:

                token = attribute.name_token

                self.add_error(
                    token.line,
                    token.column,
                    f"Column '{column_name}' already exists in table '{table_name}'"
                )

                continue

            column_names.append(column_name)

            attributes.append({
                "name": column_name,
                "type": attribute.type,
                "size": attribute.size
            })

        # Ajouter la table a la SymbolTable
        self.symbols.Ajout_table(table_name, attributes)

    # INSERT
    def check_insert(self, statement):

        table_name = statement.table_token.value

        # Vérifier si la table existe
        if not self.symbols.table_exists(table_name):

            token = statement.table_token

            self.add_error(
                token.line,
                token.column,
                f"Table '{table_name}' does not exist"
            )

            return

        attributes = self.symbols.get_table(table_name)
        values = statement.value_tokens

        # Vérifier le nombre de valeurs
        if len(values) != len(attributes):

         token = statement.table_token

         self.add_error(
             token.line,
             token.column,
             f"Expected {len(attributes)} values but got {len(values)}"
         )

         return

        # Vérifier chaque valeur
        for i in range(min(len(values), len(attributes))):

            value_token = values[i]
            attribute = attributes[i]

            expected_type = attribute["type"]
            actual_type = TOKEN_TO_TYPE[value_token.type]

            # Vérifier la compatibilité des types
            compatible = (
                actual_type == expected_type
                or (
                    expected_type == "REAL"
                    and actual_type == "INTEGER"
                )
            )

            if not compatible:

                self.add_error(
                    value_token.line,
                    value_token.column,
                    f"Type mismatch for column '{attribute['name']}': expected {expected_type}, got {actual_type}"
                )

                continue

            # Vérifier la longueur des chaines
            if (
                expected_type == "STRING"
                and attribute["size"] is not None
            ):

                value = value_token.value.strip("'’‘")

                if len(value) > attribute["size"]:

                    self.add_error(
                        value_token.line,
                        value_token.column,
                        f"String too long for column '{attribute['name']}': maximum {attribute['size']} characters"
                    )

    # SELECT

    def check_select(self, statement):

        table_name = statement.table_token.value

        # Vérifier si la table existe
        if not self.symbols.table_exists(table_name):

            token = statement.table_token

            self.add_error(
                token.line,
                token.column,
                f"Table '{table_name}' does not exist"
            )

            return

        # Vérifier les colonnes du SELECT
        if not statement.star:

            for column_token in statement.column_tokens:

                column_name = column_token.value

                if not self.symbols.column_exists(
                    table_name,
                    column_name
                ):

                    self.add_error(
                        column_token.line,
                        column_token.column,
                        f"Column '{column_name}' does not exist in table '{table_name}'"
                    )

        # Vérifier WHERE
        if statement.condition is not None:

            condition = statement.condition

            column_name = condition.column_token.value

            column = self.symbols.get_column(
                table_name,
                column_name
            )

            # Vérifier si la colonne du WHERE existe
            if column is None:

                token = condition.column_token

                self.add_error(
                    token.line,
                    token.column,
                    f"Column '{column_name}' does not exist in table '{table_name}'"
                )

                return

            # Vérifier la compatibilité des types
            value_token = condition.value_token

            expected_type = column["type"]
            actual_type = TOKEN_TO_TYPE[value_token.type]

            numeric = ("INTEGER", "REAL")

            compatible = (
                (expected_type in numeric)
                == (actual_type in numeric)
            )

            if not compatible:

                self.add_error(
                    value_token.line,
                    value_token.column,
                    f"Type mismatch in WHERE: column '{column_name}' is {expected_type}, but value is {actual_type}"
                )

            # Les chaines acceptent seulement = et !=
            operator = condition.operator_token.type

            if (
                expected_type == "STRING"
                and operator not in ("EQUALS", "DIFFERENT")
            ):

                token = condition.operator_token

                self.add_error(
                    token.line,
                    token.column,
                    "STRING columns only support = and != operators"
                )
