import os
import pyodbc
from dotenv import load_dotenv

# Load environment variables from the project root
load_dotenv()

# Read SQL Server settings
SERVER = os.getenv("SQL_SERVER")
DATABASE = os.getenv("SQL_DATABASE")
DRIVER = os.getenv("SQL_DRIVER")
TRUSTED = os.getenv("SQL_TRUSTED_CONNECTION", "yes")

# Build connection string
connection_string = (
    f"DRIVER={{{DRIVER}}};"
    f"SERVER={SERVER};"
    f"DATABASE={DATABASE};"
    f"Trusted_Connection={TRUSTED};"
)

try:
    connection = pyodbc.connect(connection_string)

    print("Successfully connected to SQL Server!")

    cursor = connection.cursor()
    cursor.execute("SELECT DB_NAME()")

    print("Connected database:", cursor.fetchone()[0])

    connection.close()

except Exception as error:
    print("Database connection failed:")
    print(error)