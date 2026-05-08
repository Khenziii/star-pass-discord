from .model import Table, TableName, TableField


class Posts(Table):
    def __init__(self):
        fields = [
            TableField("id", "TEXT"),
            TableField("notified_at_timestamp", "TEXT")
        ]

        super().__init__(TableName.POSTS, fields)
