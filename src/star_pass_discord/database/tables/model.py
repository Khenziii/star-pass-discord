import sqlite3
from enum import StrEnum
from abc import ABC
from dataclasses import dataclass


class TableName(StrEnum):
    POSTS = "posts"


@dataclass
class TableContext:
    conn: sqlite3.Connection
    cursor: sqlite3.Cursor


@dataclass
class TableField:
    name: str
    type: str


class Table(ABC):
    name: TableName
    ctx: TableContext
    fields: list[TableField]

    def __init__(self, name: TableName, fields: list[TableField]):
        self.name = name
        self.fields = fields
        self.ctx = None

    # This needs to be called before running any of the methods on the class.
    def set_context(self, ctx: TableContext):
        self.ctx = ctx

    def check_context(self):
        if self.ctx is None:
            raise Exception("Please provide this Table context before using it!")

    def initialize(self):
        self.check_context()

        columnsString = ""

        for field in self.fields:
            columnsString += f"{field.name} {field.type}, "

        columnsString = columnsString[:-2]

        query = f"CREATE TABLE IF NOT EXISTS \"{self.name}\" ({columnsString})"
        self.ctx.cursor.execute(query)
        self.ctx.conn.commit()

    def insert(self, value):
        self.check_context()

        namesString = ""
        valuesString = ""

        for field in self.fields:
            namesString += f"{field.name}, "
            valuesString += "?, "

        namesString = namesString[:-2]
        valuesString = valuesString[:-2]

        query = f"INSERT INTO {self.name} ({namesString}) VALUES ({valuesString})"
        self.ctx.cursor.execute(query, value)
        self.ctx.conn.commit()

    # TODO: refactor this later to support passing multiple field_name & value pairs.
    def find_one(self, field_name: str, value: str):
        query = f"SELECT * FROM {self.name} WHERE {field_name} = ?"
        self.ctx.cursor.execute(query, (value,))

        result = self.ctx.cursor.fetchone()
        return result
