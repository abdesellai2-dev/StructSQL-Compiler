
from compiler.errors.errors import compilererror, errorreporter


class SemanticAnalyzer:
    def __init__(self, tokens):
        self.tokens = tokens
        self.symbol_table = {}
        self.reporter = errorreporter()

    def add_error(self, line, column, message):
        error = compilererror("SEMANTIC", line, column, message)
        self.reporter.add(error)

    def get_value_type(self, token):
        if token.type == "INTEGER_NUMBER":
            return "INTEGER"#pour comparer le type de variable(INTEGER_NUMBER) avec la value(INTEGER)

        elif token.type == "REAL_NUMBER":
            return "REAL"

        elif token.type == "STRING_LITERAL":
            return "STRING"

        return "UNKNOWN"

    def add_table(self, table_name, columns):
        self.symbol_table[table_name] = columns

    def check_create(self, table_name, columns, token):
        if table_name in self.symbol_table:
            self.add_error(token.line, token.column,
                           f"Table '{table_name}' already exists")
            return False

        column_names = []

        for column in columns:
            if column["name"] in column_names: #ex create table test (id INTEGER, id STRING); id deux fois
                self.add_error(token.line, token.column,
                               f"Column '{column['name']}' is declared more than once")
                return False

            column_names.append(column["name"])

            if column["type"] == "STRING" and column["size"] is not None and column["size"] <= 0:
                self.add_error(token.line, token.column,
                               f"Invalid size for column '{column['name']}'")
                return False

        self.add_table(table_name, columns)
        return True

    def analyze_create(self, i): #i est la position de create dans tokens
        table_name = self.tokens[i + 2].value #create(i) table(i+1) table_name(i+2)
        token = self.tokens[i + 2]

        columns = []
        j = i + 4

        while self.tokens[j].type != "RIGHT_PARENTEZ":

            column_name = self.tokens[j].value #premier collone ex: id INTEGER 
            column_type = self.tokens[j + 1].type #type de premier (collone) ex: id INTEGER

            if column_type == "TYPE_INTEGER": #creation de la collone avec ces parameters
                column = {
                    "name": column_name,
                    "type": "INTEGER",
                    "size": None
                }
                j += 2 #saute token type de premier collone et token vergile(current token is virgule)

            elif column_type == "TYPE_REAL":
                column = {
                    "name": column_name,
                    "type": "REAL",
                    "size": None
                }
                j += 2

            elif column_type == "TYPE_STRING":

                size = None

                if self.tokens[j + 2].type == "LEFT_BRACKET":
                    size = int(self.tokens[j + 3].value)
                    j += 5 #5 token en passe (type string+left bracket + size + right bracket + vergule)
                else:
                    j += 2#si il a pas de size

                column = {
                    "name": column_name,
                    "type": "STRING",
                    "size": size
                }

            columns.append(column) #on ajoute la collone dans la liste de collones

            if self.tokens[j].type == "COMMA":
                j += 1

        self.check_create(table_name, columns, token)

        return j+2#j+2 pour pointe sur le token apres le parentez et semicolon ex:INSERT

    def check_insert(self, table_name, values, token):
        if table_name not in self.symbol_table:
            self.add_error(token.line, token.column,
                           f"Table '{table_name}' does not exist")
            return False

        columns = self.symbol_table[table_name] #on a deja ajoutela table dans symbol table sur CREATE ligne(51)

        if len(values) != len(columns): #si il y a pas le meme nombre de valeurs comme nombre de collons
            self.add_error(token.line, token.column,
                           f"Expected {len(columns)} values but got {len(values)}")
            return False

        for i in range(len(values)):
            value_type = self.get_value_type(values[i])
            column = columns[i]

            if value_type != column["type"] and not (
                column["type"] == "REAL" and value_type == "INTEGER" #le cas de si la collone est REAL et la valeur inséré est entier(acceptable) 
            ):
                self.add_error(
                    values[i].line,
                    values[i].column,
                    f"Type mismatch for column '{column['name']}': "
                    f"expected {column['type']} but got {value_type}"
                )

            elif column["type"] == "STRING":
                if column["size"] is not None and len(values[i].value) > column["size"]: #si size is none(valid) mais si size est précisé en compare la valeur entré avec size de collone
                    self.add_error(
                        values[i].line,
                        values[i].column,
                        f"Value exceeds size of column '{column['name']}'"
                    )
    

    def analyze_insert(self, i):
        table_name = self.tokens[i + 2].value
        token = self.tokens[i + 2]

        values = []
        j = i + 5#saute "insert into name values ( "
        while self.tokens[j].type != "RIGHT_PARENTEZ":
            if self.tokens[j].type != "COMMA": #si vergile en saute la vergile
                values.append(self.tokens[j])
            j += 1

        self.check_insert(table_name, values, token)

        return j+2

    def check_select(self, table_name, selected_columns, token):
        if table_name not in self.symbol_table:
            self.add_error(token.line, token.column,
                           f"Table '{table_name}' does not exist")
            return False

        columns = self.symbol_table[table_name]
        column_names = [column["name"] for column in columns]

        if selected_columns[0].type == "NEDJMA":
            return True

        for selected_column in selected_columns:
            if selected_column.value not in column_names: #si la colline selectioné est exist deja
                self.add_error(
                    selected_column.line,
                    selected_column.column,
                    f"Column '{selected_column.value}' does not exist "
                    f"in table '{table_name}'"
                )


    def check_where(self, table_name, column_token, operator_token, value_token):
        if table_name not in self.symbol_table:
            return False

        columns = self.symbol_table[table_name]

        column = None

        for current_column in columns:
            if current_column["name"] == column_token.value: #chercher target collone est stocker sur column 
                column = current_column
                break

        if column is None:
            self.add_error(
                column_token.line,
                column_token.column,
                f"Column '{column_token.value}' does not exist "
                f"in table '{table_name}'"
            )
            return False

        value_type = self.get_value_type(value_token)

        if value_type != column["type"] and not ( #si les de DEux types sont defirent sauf real avec integer
            column["type"] == "REAL" and value_type == "INTEGER"
        ):
            self.add_error(
                value_token.line,
                value_token.column,
                f"Type mismatch in WHERE condition: "
                f"expected {column['type']} but got {value_type}"
            )
            return False

        if column["type"] == "STRING":
            if operator_token.type not in ("EQUALS", "DIFFERENT"): #= et != sont les seul operateur accepter avec string
                self.add_error(
                    operator_token.line,
                    operator_token.column,
                    "Invalid operator for STRING column"
                )
                return False

        if column["type"] == "STRING":
            if column["size"] is not None and len(value_token.value) > column["size"]:
                self.add_error(
                    value_token.line,
                    value_token.column,
                    f"Value exceeds size of column '{column['name']}'"
                )
                return False

        return True

    def analyze_select(self, i):
        selected_columns = []
        j = i + 1

        while self.tokens[j].value != "FROM": #stocker les collones selectionné
            if self.tokens[j].type != "COMMA":
                selected_columns.append(self.tokens[j])
            j += 1

        table_token = self.tokens[j + 1] #prendre le token de nom de table car j est sur le token avant le nom (dernier collone selectionné)
        table_name = table_token.value

        self.check_select(table_name, selected_columns, table_token)

        j += 2

        if self.tokens[j].type == "WHERE":
            column_token = self.tokens[j + 1]
            operator_token = self.tokens[j + 2]
            value_token = self.tokens[j + 3]

            if table_name in self.symbol_table:
                self.check_where(
                    table_name,
                    column_token,
                    operator_token,
                    value_token
                )

            j += 4

        return j+1

    def semantic_analysis(self):
        self.symbol_table = {}
        self.reporter = errorreporter()

        i = 0

        while self.tokens[i].type != "EOF":

            if self.tokens[i].type == "CREATE":
                i = self.analyze_create(i)

            elif self.tokens[i].type == "INSERT":
                i = self.analyze_insert(i)

            elif self.tokens[i].type == "SELECT":
                i = self.analyze_select(i)

            else:
                i += 1

        return self.reporter.table_of_errors
