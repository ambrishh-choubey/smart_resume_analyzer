import pymysql
import os
from dotenv import load_dotenv

# Load variables from the .env file
load_dotenv()

def get_db_connection():
    try:
        connection = pymysql.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME")
        )
        # We removed the .is_connected() check here!
        return connection
    except Exception as e:
        print(f"Error connecting to MySQL: {e}")
        return None 