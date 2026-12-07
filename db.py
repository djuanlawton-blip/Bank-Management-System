
import mysql.connector
from getpass import getpass

# Enter the MySQL password when starting the program
db_password = getpass("Enter MySQL password: ")

# Establish a connection to the database
def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password=db_password,
        database="bank_db",
        port=3306
    )

    return connection


# Test the database connection
if __name__ == "__main__":
    connection = get_db_connection()

    if connection.is_connected():
        print("Successfully connected to bank_db!")

    connection.close()