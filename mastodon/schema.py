"""Derive an ephemeral demo database from Mastodon's generated Rails schema."""
from pathlib import Path
import re
import sqlite3


def build(app):
    schema = (app / "db/schema.rb").read_text()
    tables = re.findall(r'^  create_table "(\w+)"(.*?) do \|t\|\n(.*?)^  end$', schema, re.M | re.S)
    if len(tables) != 123:
        raise ValueError("Mastodon schema changed")
    types = dict(bigint="bigint", integer="integer", binary="blob", boolean="boolean",
                 date="date", datetime="datetime", decimal="decimal", float="real",
                 inet="varchar", json="json", jsonb="json", string="varchar", text="text")
    db = app / "db/demo.sqlite3"
    db.unlink(missing_ok=True)
    with sqlite3.connect(db) as conn:
        for name, opts, body in tables:
            primary = re.search(r'primary_key: (\[.*?\]|"\w+")', opts)
            keys = re.findall(r'"(\w+)"', primary[1]) if primary else ["id"]
            columns = [] if len(keys) > 1 else [f'"{keys[0]}" integer primary key']
            for line in body.splitlines():
                if line.startswith("    t.index "):
                    continue
                kind, field, options = re.fullmatch(r'    t\.(\w+) "(\w+)"(.*)', line).groups()
                sql = f'"{field}" ' + ("json" if "array: true" in options else types[kind])
                default = re.search(r'default: ("[^"]*"|\[\]|false|true|-?[0-9.]+)', options)
                if default:
                    value = default[1]
                    if value.startswith('"') or value == "[]":
                        value = conn.execute("SELECT quote(?)", (value.strip('"'),)).fetchone()[0]
                    sql += f" DEFAULT {value}"
                if "null: false" in options:
                    sql += " NOT NULL"
                columns.append(sql)
            if len(keys) > 1:
                columns.append("PRIMARY KEY (" + ", ".join(keys) + ")")
            conn.execute(f'CREATE TABLE "{name}" (' + ", ".join(columns) + ")")
        for name, query in re.findall(r'^  create_view "(\w+)".*?<<-SQL\n(.*?)^  SQL$', schema, re.M | re.S):
            query = re.sub(r"::(text|bigint)", "", query)
            conn.execute(f'CREATE VIEW "{name}" AS {query}')
        for table, field in (("account_stats", "account_id"), ("status_stats", "status_id"), ("statuses", "uri")):
            conn.execute(f"CREATE UNIQUE INDEX unique_{table}_{field} ON {table}({field})")
        conn.executescript(Path("seed.sql").read_text())
    conn.close()
