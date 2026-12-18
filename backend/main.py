import os
import mysql.connector
from fastapi import FastAPI

app = FastAPI()


def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )


@app.get("/")
def home():
    return {"message": "FastAPI with MySQL is running! This msg is for CI & CD, testing health cheack and rollback"}


#@app.get("/health")
#def health():
#    return {"status": "unhealthy version"}


@app.get("/students")
def get_students():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    cursor.close()
    connection.close()

    return students
