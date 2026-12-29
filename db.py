import pymysql
from pymysql.cursors import DictCursor

import config

ROLES = ("admin", "mahasiswa", "pengurus", "musyrif")

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nama VARCHAR(100) NOT NULL,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('admin','mahasiswa','pengurus','musyrif') NOT NULL,
    nim VARCHAR(30),
    musyrif_id INT UNSIGNED,
    dibuat TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (musyrif_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
"""

def _buka(database=None):
    return pymysql.connect(
        host=config.DB_HOST, port=config.DB_PORT, user=config.DB_USER,
        password=config.DB_PASSWORD, database=database,
        charset="utf8mb4", cursorclass=DictCursor, autocommit=True)

class Database:
    """Pembungkus tipis: execute() mengembalikan cursor, `with` = transaksi."""
    def __init__(self):
        self.conn = _buka(config.DB_NAME)

    def execute(self, sql, params=None):
        cur = self.conn.cursor()
        cur.execute(sql, params)
        return cur

    def __enter__(self):
        self.conn.begin()
        return self

    def __exit__(self, jenis, *_):
        if jenis:
            self.conn.rollback()
        else:
            self.conn.commit()

    def close(self):
        self.conn.close()

def connect():
    return Database()

def init_db():
    """Buat database dan tabel bila belum ada."""
    conn = _buka()
    with conn, conn.cursor() as cur:
        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{config.DB_NAME}` CHARACTER SET utf8mb4")
        cur.execute(f"USE `{config.DB_NAME}`")
        cur.execute(SCHEMA)
