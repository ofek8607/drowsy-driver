import mysql.connector

DB_CONFIG = {
    "host": "127.0.0.1",
    "user": "root",
    "password": "1234",
    "database": "drowsy_driversql",
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)