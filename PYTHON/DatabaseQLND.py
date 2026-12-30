import mysql.connector
from mysql.connector import Error

def get_connection():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="12345",
            database="quanlynongduoc"
        )
    except Error as e:
        print("Lỗi kết nối MySQL:", e)
        return None