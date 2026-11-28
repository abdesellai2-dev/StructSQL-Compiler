from compiler.errors.errors import compilererror, errorreporter

#LE LL(1) ET LA METHODE EST SUR LE FICHIER "LL(1).txt" Sur le meme chemin de ce fichier
class Parser:
    
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0
        self.reporter = errorreporter()
        self.pile = ["$", "Program"]
        self.table = { #table d'analyse preductive 
            "Program": { #ex:program(non terminal) PROGRAMME (teminal) et [PROGRAMME,IDENTIFIER ....](la regle)
                # 
                    "PROGRAMME": ["PROGRAMME", "IDENTIFIER", "SEMICOLON", "Declarations", "Instructions", "FIN"]
                },

            "Declarations": {
                    "CREATE": ["CreateStatement", "Declarations"],
                    "INSERT": [],
                    "SELECT": [],
                    "FIN": []
                },

            "Instructions": {
                    "INSERT": ["InsertStatement", "Instructions"],
                    "SELECT": ["SelectStatement", "Instructions"],
                    "FIN": []
                },

            "CreateStatement": {
                    "CREATE": ["CREATE", "TABLE", "IDENTIFIER", "LEFT_PARENTEZ", "AttributeList", "RIGHT_PARENTEZ", "SEMICOLON"]
                },

            "AttributeList": {
                    "IDENTIFIER": ["Attribute", "Attributesuite"]
                },

            "Attributesuite": {
                    "COMMA": ["COMMA", "Attribute", "Attributesuite"],
                    "RIGHT_PARENTEZ": []
                },

            "Attribute": {
                    "IDENTIFIER": ["IDENTIFIER", "Type"]
                },

            "Type": {
                    "TYPE_INTEGER": ["TYPE_INTEGER"],
                    "TYPE_REAL": ["TYPE_REAL"],
                    "TYPE_STRING": ["TYPE_STRING", "Sizebetweenbracket"]
                },

            "Sizebetweenbracket": {
                    "LEFT_BRACKET": ["LEFT_BRACKET", "INTEGER_NUMBER", "RIGHT_BRACKET"],
                    "COMMA": [],
                    "RIGHT_PARENTEZ": []
                },

            "InsertStatement": {
                    "INSERT": ["INSERT", "INTO", "IDENTIFIER", "VALUES", "LEFT_PARENTEZ", "ValueList", "RIGHT_PARENTEZ", "SEMICOLON"]
                },

            "ValueList": {
                    "INTEGER_NUMBER": ["Value", "Valuesuite"],
                    "REAL_NUMBER": ["Value", "Valuesuite"],
                    "STRING_LITERAL": ["Value", "Valuesuite"]
                },

            "Valuesuite": {
                    "COMMA": ["COMMA", "Value", "Valuesuite"],
                    "RIGHT_PARENTEZ": []
                },

            "Value": {
                    "INTEGER_NUMBER": ["INTEGER_NUMBER"],
                    "REAL_NUMBER": ["REAL_NUMBER"],
                    "STRING_LITERAL": ["STRING_LITERAL"]
            },

            "SelectStatement": {
                    "SELECT": ["SELECT", "SelectList", "FROM", "IDENTIFIER", "WhereWord", "SEMICOLON"]
                },

            "SelectList": {
                    "NEDJMA": ["NEDJMA"],
                    "IDENTIFIER": ["IDENTIFIER", "Idsuite"]
                },

            "Idsuite": {
                    "COMMA": ["COMMA", "IDENTIFIER", "Idsuite"],
                    "FROM": []
                },

            "WhereWord": {
                    "WHERE": ["WHERE", "Condition"],
                    "SEMICOLON": []
                },

            "Condition": {
                    "IDENTIFIER": ["IDENTIFIER", "Comparison", "Value"]
                },

            "Comparison": {
                    "EQUALS": ["EQUALS"],
                    "DIFFERENT": ["DIFFERENT"],
                    "LESS_THAN": ["LESS_THAN"],
                    "GREATER_THAN": ["GREATER_THAN"],
                    "LESS_THAN_EQUAL": ["LESS_THAN_EQUAL"],
                    "GREATER_THAN_EQUAL": ["GREATER_THAN_EQUAL"]
                }
            }

        
    def current_token(self):
        if self.position < len(self.tokens):
            if self.tokens[self.position].type == "EOF":
                return "$"
            return self.tokens[self.position].type
        return "$" #NO TOKENS RESTANT

    


    def avance(self):
        self.position += 1
    def parse(self):
        while(self.current_token()!="$"):
            currenttoken= self.current_token()
            token = self.tokens[self.position] #j'ai ajoute ca just pour utiliser la line et colonne de ce token sur l'affichage d'erruer
            sommet=self.pile[-1] #
            if sommet in self.table: #mean sommet de la pile est non terminal
                if currenttoken in self.table[sommet]:
                 profuctionrule= self.table[sommet][currenttoken]
                 self.pile.pop() # en peut appliqué pop sur les list mais push non donc on utilise append
                 for c in reversed(profuctionrule): #implimentaion de la regle sur la pile
                        self.pile.append(c)
                else:
                    self.add_error(
                            token.line,
                            token.column,
                            f"Unexpected token {currenttoken}"
                        )
                    return False
            else: 
                if sommet == currenttoken:
                    self.pile.pop()
                    self.avance()
                else:
                    self.add_error(
                                token.line,
                                token.column,
                                f"Expected {sommet}, but found {currenttoken}"
                            )
                    return False
        if self.pile[-1] == "$":
            return True
        else:
            self.add_error(
                self.tokens[self.position].line,
                self.tokens[self.position].column,
                f"Unexpected end of input, expected {self.pile[-1]}"
            )
            return False
    def add_error(self, line, column, message):#exactement comme la fonctions add_error sur lexer
        error = compilererror("SYNTAX", line, column, message)
        self.reporter.add(error)



        
    