# database.py
# This script handles the connection to the MySQL database and fetches student data.

import pandas as pd
import mysql.connector
from mysql.connector import Error

def create_db_connection(host_name, user_name, user_password, db_name, port):
    """Creates a connection to the MySQL database."""
    connection = None
    try:
        connection = mysql.connector.connect(
            host=host_name,
            user=user_name,
            passwd=user_password,
            database=db_name,
            port=port,
            ssl_disabled=True # --- FIX: Disables SSL to resolve connection error ---
        )
        print("✅ MySQL Database connection successful")
    except Error as e:
        print(f"Error: '{e}' occurred")
    return connection

def fetch_data(connection, query, params=None):
    """Fetches data from the database using a provided query and returns a DataFrame."""
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(query, params or ())
        result = cursor.fetchall()
        df = pd.DataFrame(result)
        # print(f"✅ Successfully fetched {len(df)} rows.") # Commented out for cleaner CLI output
        return df
    except Error as e:
        print(f"Error: '{e}' occurred")
        return pd.DataFrame()

def get_all_data(connection):
    """Fetches all data for training."""
    print("Fetching all data for training...")
    # --- Corrected table names based on user feedback ---
    query_demographics = "SELECT * FROM Students"
    query_academics = "SELECT * FROM Exam_Record"
    query_attendance = "SELECT * FROM Term_Attendance"
    
    data = {
        "demographics": fetch_data(connection, query_demographics),
        "academics": fetch_data(connection, query_academics),
        "attendance": fetch_data(connection, query_attendance)
    }
    print("✅ All data fetched.")
    return data

def get_student_data(connection, student_id):
    """Fetches all records for a single student ID."""
    print(f"\nFetching all records for student_id: {student_id}...")
    # --- Corrected table names based on user feedback ---
    query_demographics = "SELECT * FROM Students WHERE student_id = %s"
    query_academics = "SELECT * FROM Exam_Record WHERE student_id = %s"
    query_attendance = "SELECT * FROM Term_Attendance WHERE student_id = %s"
    
    return {
        "demographics": fetch_data(connection, query_demographics, (student_id,)),
        "academics": fetch_data(connection, query_academics, (student_id,)),
        "attendance": fetch_data(connection, query_attendance, (student_id,))
    }
