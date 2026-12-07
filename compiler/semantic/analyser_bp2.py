from compiler.parser.parser import Parser
from compiler.semantic.symbol_table import SymbolTable
from compiler.errors.errors import compilererror, errorreporter

TOKEN_TO_TYPE = {
    "TYPE_INTEGER": "INTEGER",
    "INTEGER_NUMBER": "INTEGER",
    "TYPE_REAL": "REAL",
    "REAL_NUMBER": "REAL",
    "TYPE_STRING": "STRING",
    "STRING_LITERAL": "STRING"
}


class SemanticAnalyzer:

    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0
        self.last = None              # dernier token reconnu
        self.symbols = SymbolTable()
        self.reporter = errorreporter()

        # attributs (variables)
        self.table_token = None       # nom de la table (herite par les listes)
        self.col_token = None
        self.type = None              # Type.type
        self.taille = None            # Type.taille
        self.colonnes = []            # AttributeList.liste
        self.valeurs = []             # ValueList.liste
        self.cols_select = []         # SelectList.liste
        self.cond_col = None
        self.cond_op = None
        self.cond_val = None

        # table LL(1) du parser + regles semantiques (#nom) ajoutees aux productions
        self.table = Parser([]).table
        t = self.table
        t["CreateStatement"]["CREATE"] = ["CREATE", "TABLE", "IDENTIFIER", "#nom_table", "LEFT_PARENTEZ", "AttributeList", "RIGHT_PARENTEZ", "SEMICOLON", "#fin_create"]
        t["Attribute"]["IDENTIFIER"] = ["IDENTIFIER", "#nom_col", "Type", "#ajout_colonne"]
        t["Type"]["TYPE_INTEGER"] = ["TYPE_INTEGER", "#type_integer"]
        t["Type"]["TYPE_REAL"] = ["TYPE_REAL", "#type_real"]
        t["Type"]["TYPE_STRING"] = ["TYPE_STRING", "#type_string", "Sizebetweenbracket"]
        t["Sizebetweenbracket"]["LEFT_BRACKET"] = ["LEFT_BRACKET", "INTEGER_NUMBER", "#taille", "RIGHT_BRACKET"]
        t["InsertStatement"]["INSERT"] = ["INSERT", "INTO", "IDENTIFIER", "#nom_table", "VALUES", "LEFT_PARENTEZ", "ValueList", "RIGHT_PARENTEZ", "SEMICOLON", "#fin_insert"]
        for k in ("INTEGER_NUMBER", "REAL_NUMBER", "STRING_LITERAL"):
            t["ValueList"][k] = ["Value", "#valeur", "Valuesuite"]
        t["Valuesuite"]["COMMA"] = ["COMMA", "Value", "#valeur", "Valuesuite"]
        t["SelectStatement"]["SELECT"] = ["SELECT", "SelectList", "FROM", "IDENTIFIER", "#nom_table", "WhereWord", "SEMICOLON", "#fin_select"]
        t["SelectList"]["IDENTIFIER"] = ["IDENTIFIER", "#col_select", "Idsuite"]
        t["Idsuite"]["COMMA"] = ["COMMA", "IDENTIFIER", "#col_select", "Idsuite"]
        t["Condition"]["IDENTIFIER"] = ["IDENTIFIER", "#cond_col", "Comparison", "#cond_op", "Value", "#cond_val"]

    def add_error(self, line, column, message):
        error = compilererror("SEMANTIC", line, column, message)
        self.reporter.add(error)

    # meme boucle (pile) que le parser, mais on execute les regles semantiques
    def analyze(self):
        pile = ["$", "Program"]
        while pile[-1] != "$":
            sommet = pile[-1]
            token = self.tokens[self.position]
            if sommet.startswith("#"):                 # regle semantique
                pile.pop()
                getattr(self, "regle_" + sommet[1:])()
            elif sommet in self.table:                 # non terminal
                pile.pop()
                for symbole in reversed(self.table[sommet][token.type]):
                    pile.append(symbole)
            else:                                      # terminal
                pile.pop()
                self.last = token
                self.position += 1
        return not self.reporter.has_errors()

    # ---------- regles semantiques ----------

    def regle_nom_table(self):
        self.table_token = self.last

    def regle_nom_col(self):
        self.col_token = self.last

    def regle_ajout_colonne(self):
        self.colonnes.append({"token": self.col_token, "type": self.type, "size": self.taille})

    def regle_type_integer(self):
        self.type, self.taille = "INTEGER", None

    def regle_type_real(self):
        self.type, self.taille = "REAL", None

    def regle_type_string(self):
        self.type, self.taille = "STRING", None

    def regle_taille(self):
        self.taille = int(self.last.value)

    def regle_valeur(self):
        self.valeurs.append(self.last)

    def regle_col_select(self):
        self.cols_select.append(self.last)

    def regle_cond_col(self):
        self.cond_col = self.last

    def regle_cond_op(self):
        self.cond_op = self.last

    def regle_cond_val(self):
        self.cond_val = self.last

    def regle_fin_create(self):
        table = self.table_token

        if self.symbols.table_exists(table.value):
            self.add_error(table.line, table.column, f"Table '{table.value}' already exists")
        else:
            attributes = []
            noms = []
            for colonne in self.colonnes:
                name = colonne["token"]
                if name.value in noms:
                    self.add_error(name.line, name.column, f"Column '{name.value}' already exists in table '{table.value}'")
                    continue
                noms.append(name.value)
                attributes.append({"name": name.value, "type": colonne["type"], "size": colonne["size"]})
            self.symbols.Ajout_table(table.value, attributes)

        self.colonnes = []

    def regle_fin_insert(self):
        table = self.table_token
        attributes = self.symbols.get_table(table.value)

        if attributes is None:
            self.add_error(table.line, table.column, f"Table '{table.value}' does not exist")

        elif len(self.valeurs) != len(attributes):
            self.add_error(table.line, table.column, f"Expected {len(attributes)} values but got {len(self.valeurs)}")

        else:
            for attribute, value in zip(attributes, self.valeurs):
                expected_type = attribute["type"]
                actual_type = TOKEN_TO_TYPE[value.type]

                compatible = (
                    actual_type == expected_type
                    or (expected_type == "REAL" and actual_type == "INTEGER")
                )

                if not compatible:
                    self.add_error(value.line, value.column,
                                   f"Type mismatch for column '{attribute['name']}': expected {expected_type}, got {actual_type}")
                    continue

                if expected_type == "STRING" and attribute["size"] is not None:
                    if len(value.value) > attribute["size"]:
                        self.add_error(value.line, value.column,
                                       f"String too long for column '{attribute['name']}': maximum {attribute['size']} characters")

        self.valeurs = []

    def regle_fin_select(self):
        table = self.table_token

        if not self.symbols.table_exists(table.value):
            self.add_error(table.line, table.column, f"Table '{table.value}' does not exist")
        else:
            for colonne in self.cols_select:
                if not self.symbols.column_exists(table.value, colonne.value):
                    self.add_error(colonne.line, colonne.column,
                                   f"Column '{colonne.value}' does not exist in table '{table.value}'")
            if self.cond_col is not None:
                self.verifier_condition(table)

        self.cols_select = []
        self.cond_col = None

    def verifier_condition(self, table):
        column = self.symbols.get_column(table.value, self.cond_col.value)

        if column is None:
            self.add_error(self.cond_col.line, self.cond_col.column,
                           f"Column '{self.cond_col.value}' does not exist in table '{table.value}'")
            return

        expected_type = column["type"]
        actual_type = TOKEN_TO_TYPE[self.cond_val.type]

        compatible = (
            actual_type == expected_type
            or (expected_type == "REAL" and actual_type == "INTEGER")
        )

        if not compatible:
            self.add_error(self.cond_val.line, self.cond_val.column,
                           f"Type mismatch in WHERE: column '{self.cond_col.value}' is {expected_type}, but value is {actual_type}")

        if expected_type == "STRING" and self.cond_op.type not in ("EQUALS", "DIFFERENT"):
            self.add_error(self.cond_op.line, self.cond_op.column,
                           "STRING columns only support = and != operators")