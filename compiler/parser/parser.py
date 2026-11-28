from compiler.errors.errors import compilererror, errorreporter

#LE LL(1) ET LA METHODE EST SUR LE FICHIER "LL(1).txt" Sur le meme chemin de ce fichier
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0
        self.reporter = errorreporter()
    
    def avance(self):
        self.position += 1

    def program():
        ee
    