import mysql.connector
from .db import get_connection

def insert_sql(name, job_title, email, company, phone, company_website, source_url, industry):
    conn = get_connection()
    cursor = conn.cursor()

    sql = '''
    INSERT INTO leads (
        name,
        job_title,
        email,
        company,
        phone,
        company_website,
        source_url,
        scrape_date,
        industry
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, CURDATE(), %s)
    '''

    try:
        cursor.execute(sql, (name, job_title, email, company, phone, company_website, source_url, industry))
        conn.commit()
    except mysql.connector.IntegrityError:
        print(f"Duplicate or invalid entry: {email}")
    except Exception as e:
        print(f"Error inserting record: {e}")
    finally:
        conn.close()