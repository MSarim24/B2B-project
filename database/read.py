import mysql.connector
from .db import get_connection

def read_Sql(industry,scrape_date = None):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        if scrape_date:
            cursor.execute("SELECT * FROM leads WHERE scrape_date = %s AND industry = %s",(scrape_date,industry))
        else:
            cursor.execute("SELECT * FROM leads WHERE industry = %s",(industry,))
        
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]

        # Return a list of dictionaries: [{col1: val1, col2: val2, ...}, ...]
        results = [dict(zip(columns, row)) for row in rows]
        return results

    except mysql.connector.Error as err:
        print(f"Error: {err}")
        return []

    finally:
        cursor.close()
        conn.close()