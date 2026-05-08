import sqlite3
from .tables import Table, TableName, TableContext, Posts


class Database:
    tables: list[Table]
    _conn: sqlite3.Connection
    _cursor: sqlite3.Cursor

    def __init__(self):
        self.tables = [Posts()]
        self._conn = sqlite3.connect("database.db")
        self._cursor = self._conn.cursor()

    def get_table_by_name(self, name: TableName) -> Table | None:
        for table in self.tables:
            if table.name == name:
                return table

        return None

    def initialize(self):
        ctx = TableContext(self._conn, self._cursor)

        for table in self.tables:
            table.set_context(ctx)
            table.initialize()


database = Database()
