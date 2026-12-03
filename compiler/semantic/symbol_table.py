
class SymbolTable:

    def __init__(self):
        self.tables = {}

    def Ajout_table(self, table_name, attributes):
        if self.table_exists(table_name):
            return False

        self.tables[table_name] = attributes
        return True

    def table_exists(self, table_name):
        return table_name in self.tables

    def get_table(self, table_name):
        return self.tables.get(table_name)

    def column_exists(self, table_name, column_name):
        if not self.table_exists(table_name):
            return False

        for attribute in self.tables[table_name]:
            if attribute["name"] == column_name:
                return True

        return False

    def get_column(self, table_name, column_name):
        if not self.table_exists(table_name):
            return None

        for attribute in self.tables[table_name]:
            if attribute["name"] == column_name:
                return attribute

        return None
