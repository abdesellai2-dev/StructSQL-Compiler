class CodeGenerator:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0
        self.tables = {}

    def current(self):
        return self.tokens[self.position]

    def execute(self):
        while self.current().type != "EOF":
            if self.current().type == "CREATE":
                self.create_table()
            elif self.current().type == "INSERT":
                self.insert_into()
            elif self.current().type == "SELECT":
                self.select_from()
            else:
                self.position += 1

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

        f = open(table_name + ".dat", "w")
        f.close()

    def insert_into(self):
        table_name = self.tokens[self.position + 2].value
        self.position += 5  # INSERT INTO name VALUES (

        values = []
        while self.current().type != "RIGHT_PARENTEZ":
            if self.current().type != "COMMA":
                values.append(self.current().value)
            self.position += 1

        self.position += 2  # ) ;

        f = open(table_name + ".dat", "a")
        f.write(",".join(values) + "\n")
        f.close()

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
        if selected_columns == ["*"]:
            indexes = list(range(len(columns)))
        else:
            indexes = []
            for name in selected_columns:
                for i in range(len(columns)):
                    if columns[i]["name"] == name:
                        indexes.append(i)

        f = open(table_name + ".dat", "r")
        for line in f:
            row = line.strip().split(",")

            if condition is not None:
                column_name, operator, value = condition
                column_index = 0
                column_type = ""

                for i in range(len(columns)):
                    if columns[i]["name"] == column_name:
                        column_index = i
                        column_type = columns[i]["type"]
                        break

                left = row[column_index]
                right = value

                if column_type in ("TYPE_INTEGER", "TYPE_REAL"):
                    left = float(left)
                    right = float(right)

                if operator == "=" and left != right:
                    continue
                elif operator == "!=" and left == right:
                    continue
                elif operator == "<" and not left < right:
                    continue
                elif operator == ">" and not left > right:
                    continue
                elif operator == "<=" and not left <= right:
                    continue
                elif operator == ">=" and not left >= right:
                    continue

            result = [row[i] for i in indexes]
            print(", ".join(result))

        f.close()
