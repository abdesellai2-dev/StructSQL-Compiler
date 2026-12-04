
TOKEN_TO_TYPE = {
    "TYPE_INTEGER": "INTEGER",#age INTEGER
    "INTEGER_NUMBER": "INTEGER", #example WHERE age = 20
    #donc on vérefier si la valeur est de meme type que le type de la colonne (age = "abdou") => error
    "TYPE_REAL": "REAL",
    "REAL_NUMBER": "REAL",
    "TYPE_STRING": "STRING",
    "STRING_LITERAL": "STRING"
}


class Attribute:
    def __init__(self, name_token, type, size):#CREATE TABLE student( age INTEGER,moyenne REAL)
        self.name_token = name_token
        self.type = type
        self.size = size # taille de String ,sinon none 

class CreateStatement: #create = CreateStatement(token_etudiant,[age, nom])
    def __init__(self, table_token, attributes):
        self.table_token = table_token 
        self.attributes = attributes


class InsertStatement:
    def __init__(self, table_token, value_tokens):
        self.table_token = table_token
        self.value_tokens = value_tokens #on garde les valeurs pour les utiliser ulterieurement 


class Condition:
    def __init__(self, column_token, operator_token, value_token): 
        self.column_token = column_token
        self.operator_token = operator_token
        self.value_token = value_token


class SelectStatement:#star = True or False, condition peut etre None 
    def __init__(self, star, column_tokens, table_token, condition):
        self.star = star #SELECT *
        self.column_tokens = column_tokens # SELECT age,moyenne
        self.table_token = table_token # FROM table_name
        self.condition = condition #WHERE age=20


class Program:
    def __init__(self, name_token, statements):
        self.name_token = name_token
        self.statements = statements # list of toutes les statements (create,insert,select)
