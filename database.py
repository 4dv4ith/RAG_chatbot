
import sqlite3


class Database:

    # Database configuration
    def __init__(self, db_name="ai_document_chatbot.db"):
        self.db_name = db_name

        # Create tables automatically
        self.create_tables()

    # Database connection
    def connect(self):
        conn = sqlite3.connect(self.db_name)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    # Allowed tables and columns
    ALLOWED_TABLES = {
        "users": {
            "id", "name", "email", "password_hash",
            "role", "created_at"
        },

        "documents": {
            "id", "user_id", "filename", "file_path",
            "status", "created_at"
        },

        "messages": {
            "id", "user_id", "document_id",
            "role", "content", "created_at"
        }
    }

    # Create database tables
    def create_tables(self):

        with self.connect() as conn:

            cursor = conn.cursor()

            # Users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    role TEXT DEFAULT 'user',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Documents table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    filename TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    status TEXT DEFAULT 'uploaded',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(user_id)
                        REFERENCES users(id)
                        ON DELETE CASCADE
                )
            """)

            # Messages table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    document_id INTEGER,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(user_id)
                        REFERENCES users(id)
                        ON DELETE CASCADE,
                    FOREIGN KEY(document_id)
                        REFERENCES documents(id)
                        ON DELETE SET NULL
                )
            """)

    # Validate table
    def validate_table(self, table):

        if table not in self.ALLOWED_TABLES:
            raise ValueError("Invalid table name")

    # Validate columns
    def validate_columns(self, table, data):

        self.validate_table(table)

        columns = set(data.keys())

        allowed_columns = self.ALLOWED_TABLES[table] - {
            "id", "created_at"
        }

        if not columns:
            raise ValueError("No data provided")

        if not columns.issubset(allowed_columns):
            raise ValueError("Invalid column name")

    # CREATE operation
    def create(self, table, data):

        self.validate_columns(table, data)

        columns = list(data.keys())

        column_names = ", ".join(columns)
        placeholders = ", ".join(["?"] * len(columns))

        query = f"""
            INSERT INTO {table} ({column_names})
            VALUES ({placeholders})
        """

        with self.connect() as conn:

            cursor = conn.cursor()

            cursor.execute(query, tuple(data.values()))

            return cursor.lastrowid

    # READ operation
    def read(self, table, record_id=None):

        self.validate_table(table)

        query = f"SELECT * FROM {table}"

        with self.connect() as conn:

            cursor = conn.cursor()

            if record_id is not None:

                query += " WHERE id = ?"

                cursor.execute(query, (record_id,))

                return cursor.fetchone()

            else:

                query += " ORDER BY id"

                cursor.execute(query)

                return cursor.fetchall()

    # UPDATE operation
    def update(self, table, record_id, data):

        self.validate_columns(table, data)

        assignments = ", ".join(
            [f"{column} = ?" for column in data.keys()]
        )

        query = f"""
            UPDATE {table}
            SET {assignments}
            WHERE id = ?
        """

        values = tuple(data.values()) + (record_id,)

        with self.connect() as conn:

            cursor = conn.cursor()

            cursor.execute(query, values)

            return cursor.rowcount

    # DELETE operation
    def delete(self, table, record_id):

        self.validate_table(table)

        query = f"DELETE FROM {table} WHERE id = ?"

        with self.connect() as conn:

            cursor = conn.cursor()

            cursor.execute(query, (record_id,))

            return cursor.rowcount
    # Find one user without loading the complete users table.
    def find_user(self, email):
        with self.connect() as conn:
            return conn.execute(
                "SELECT * FROM users WHERE email = ?",
                (email.strip().lower(),)
            ).fetchone()

    # Count records without loading them into Python.
    def count(self, table, role=None):
        self.validate_table(table)
        query, values = f"SELECT COUNT(*) FROM {table}", ()
        if table == "users" and role:
            query, values = query + " WHERE role = ?", (role,)
        with self.connect() as conn:
            return conn.execute(query, values).fetchone()[0]

    # Read only the records belonging to one user.
    def read_user_messages(self, user_id):
        with self.connect() as conn:
            return conn.execute(
                "SELECT * FROM messages WHERE user_id = ? ORDER BY id",
                (user_id,)
            ).fetchall()

