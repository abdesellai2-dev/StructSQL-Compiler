class CodeGenerator:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0
        self.tables = {}
        self.code = []                      # lignes du programme genere

    def current(self):
        return self.tokens[self.position]

    def generate(self):
        self.code = ["#Programme: " + self.tokens[1].value, ""]
        while self.current().type != "EOF":
            if self.current().type == "CREATE":
                self.create_table()
            elif self.current().type == "INSERT":
                self.insert_into()
            elif self.current().type == "SELECT":
                self.select_from()
            else:
                self.position += 1
        return "\n".join(self.code)

    def create_table(self):
        table_name = self.tokens[self.position + 2].value
        self.position += 4  # CREATE TABLE name (

        columns = []
        while self.current().type != "RIGHT_PARENTEZ":
            column_name = self.current().value
            column_type = self.tokens[self.position + 1].type

            columns.append({"name": column_name, "type": column_type})
            self.position += 2

            if column_type == "TYPE_STRING" and self.current().type == "LEFT_BRACKET":
                self.position += 3  # [ size ]

            if self.current().type == "COMMA":
                self.position += 1

        self.position += 2  # ) ;
        self.tables[table_name] = columns

        self.code.append("# CREATE TABLE " + table_name)#commentaire 
        self.code.append('open("' + table_name + '.dat", "w").close()')
        self.code.append("")

    def insert_into(self):
        table_name = self.tokens[self.position + 2].value
        self.position += 5  # INSERT INTO name VALUES (

        values = []
        while self.current().type != "RIGHT_PARENTEZ":
            if self.current().type != "COMMA":
                values.append(self.current().value)
            self.position += 1

        self.position += 2  # ) ;

        columns = self.tables[table_name]
        for i in range(len(values)):
            if columns[i]["type"] == "TYPE_REAL":
                values[i] = str(float(values[i]))        # 16 -> "16.0"

        self.code.append("# INSERT INTO " + table_name)
        self.code.append('with open("' + table_name + '.dat", "a") as f:')
        self.code.append("    f.write(" + repr(" ".join(values) + "\n") + ")")
        self.code.append("")

    def select_from(self):
        selected_columns = []
        self.position += 1  # SELECT

        while self.current().type != "FROM":
            if self.current().type != "COMMA":
                selected_columns.append(self.current().value)
            self.position += 1

        self.position += 1  # FROM
        table_name = self.current().value
        self.position += 1

        condition = None
        if self.current().type == "WHERE":
            column_name = self.tokens[self.position + 1].value
            operator = self.tokens[self.position + 2].value
            value = self.tokens[self.position + 3].value
            condition = (column_name, operator, value)
            self.position += 4

        self.position += 1  # ;

        columns = self.tables[table_name]
        if selected_columns == ["*"]: #toutes les collones
            selected_columns = [column["name"] for column in columns]

        indexes = []
        for name in selected_columns:
            for i in range(len(columns)):
                if columns[i]["name"] == name:
                    indexes.append(i)

        self.code.append("# SELECT " + ", ".join(selected_columns) + " FROM " + table_name)
        self.code.append("print(" + repr(" ".join(selected_columns)) + ")")
        self.code.append('with open("' + table_name + '.dat") as f:')
        self.code.append("    for line in f:")
        self.code.append("        v = line.split()")

        indent = "        "

        if condition is not None:
            column_name, operator, value = condition

            for i in range(len(columns)):#on cherche la collone qui est dans la condition
                if columns[i]["name"] == column_name:
                    column_index = i
                    column_type = columns[i]["type"]

            if column_type == "TYPE_INTEGER": #avant operator
                left = "int(v[" + str(column_index) + "])"
            elif column_type == "TYPE_REAL":
                left = "float(v[" + str(column_index) + "])"
            else:
                left = "v[" + str(column_index) + "]"
                value = repr(value)                       # texte entre quotes

            if operator == "=":
                operator = "=="

            self.code.append("        if " + left + " " + operator + " " + value + ":")
            indent = "            "

        result = ["v[" + str(i) + "]" for i in indexes] #v contient touts la lignes et indexes contiet les collones targets c tout
        self.code.append(indent + "print(" + ", ".join(result) + ")")#resultat final
        self.code.append("")