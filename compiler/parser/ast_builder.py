from compiler.parser.ast_nodes import (
    TOKEN_TO_TYPE,
    Attribute,
    CreateStatement,InsertStatement,SelectStatement,Condition,Program
)


class AstBuilder:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0

    def current(self):
        return self.tokens[self.position]

    def advance(self):
        self.position += 1

    def build_create(self):
        attributes = []
        #je saute les deux token CREATE TABLE
        self.advance()
        self.advance()

        table_token = self.current()
        self.advance()

        #saute (
        self.advance()

        
        while True:
            #read attributes
            name_token = self.current()
            self.advance()

            #attribute type            
            type_token = self.current()
            self.advance()

            #si le type est INTEGER ou REEL
            size = None

            #sinon 
            if (type_token.type == "TYPE_STRING"
                    and self.current().type == "LEFT_BRACKET"):

                self.advance()
                size = int(self.current().value)
                self.advance()
                self.advance()

            #creation de l'attribut
            attribute = Attribute(
                name_token,
                TOKEN_TO_TYPE[type_token.type],#ex TYPE_INTEGER => INTEGER
                size
            )

            attributes.append(attribute)

            # check si il a un autre attribut
            if self.current().type == "COMMA":
                self.advance()
            else:
                break

        # saute ) et ;
        self.advance()
        self.advance()

        return CreateStatement(table_token, attributes)
    def build_insert(self):
        # saute INSERT INTO
        self.advance()
        self.advance()

        # NOM de table
        table_token = self.current()
        self.advance()

        # saute VALUES et (
        self.advance()
        self.advance()

        # reading values
        value_tokens = []

        while True:
            value_token = self.current()
            value_tokens.append(value_token)
            self.advance()

            # si il a une autre valeur
            if self.current().type == "COMMA":
                self.advance()
            else:
                break

        # saute ) et ;
        self.advance()
        self.advance()

        return InsertStatement(table_token, value_tokens)
    def build_select(self):
        # saute SELECT
        self.advance()

        star = False
        column_tokens = []

        # si il a * => star = True
        if self.current().type == "NEDJMA":
            star = True
            self.advance()

        # reading column name
        else:
            while True:
                column_tokens.append(self.current())
                self.advance()

                if self.current().type == "COMMA":
                    self.advance()
                else:
                    break

        # saute FROM
        self.advance()

        # nom du table
        table_token = self.current()
        self.advance()

        condition = None

        # si il a WHERE
        if self.current().type == "WHERE":
            self.advance()

            column_token = self.current()#age
            self.advance()

            operator_token = self.current()#>
            self.advance()

            value_token = self.current()#20
            self.advance()

            condition = Condition( #age > 20
                column_token,
                operator_token,
                value_token
            )

        # saute ;
        self.advance()

        return SelectStatement(
            star,
            column_tokens,
            table_token,
            condition
        )
    def build_program(self):
        # saute PROGRAMME
        self.advance()

        # programme name
        name_token = self.current()
        self.advance()

        # saute ;
        self.advance()

        statements = []

        # reading until FIN
        while self.current().type != "FIN":

            if self.current().type == "CREATE":
                statement = self.build_create()

            elif self.current().type == "INSERT":
                statement = self.build_insert()

            elif self.current().type == "SELECT":
                statement = self.build_select()

            statements.append(statement)

        return Program(name_token, statements)