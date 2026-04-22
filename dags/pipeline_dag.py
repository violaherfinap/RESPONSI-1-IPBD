from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import requests
import psycopg2
import dateutil.parser

default_args = {
    'owner': 'Viola Herfina',
    'depends_on_past': False,
    'start_date': datetime(2026, 4, 20),
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

def fetch_and_store_data():
    response = requests.get("http://host.docker.internal:8000/articles")
    data = response.json()
    articles = data.get("articles", [])
    
    # Koneksi ke container PostgreSQL
    conn = psycopg2.connect(
        host="postgres",
        port="5432",
        database="airflow",
        user="airflow",
        password="airflow"
    )
    cursor = conn.cursor()
    
    # Membuat tabel wired_articles
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS wired_articles (
            id SERIAL PRIMARY KEY,
            title TEXT,
            url TEXT,
            description TEXT,
            author TEXT,
            scraped_at TIMESTAMP
        )
    ''')
    
    for item in articles:
        # 1. TRANSFORMASI TANGGAL
        raw_date = item['scraped_at']
        clean_date = dateutil.parser.isoparse(raw_date).strftime('%Y-%m-%d %H:%M:%S')
        
        # 2. TRANSFORMASI AUTHOR (Pembersihan Permanen)
        # Menghapus kata "By" di depan nama author secara otomatis [cite: 190]
        raw_author = item.get('author', '')
        clean_author = raw_author.replace('By ', '').replace('By', '').strip()
        
        cursor.execute('''
            INSERT INTO wired_articles (title, url, description, author, scraped_at)
            VALUES (%s, %s, %s, %s, %s)
        ''', (item['title'], item['url'], item['description'], clean_author, clean_date))
        
    conn.commit()
    cursor.close()
    conn.close()
    print("Berhasil memasukkan data bersih ke PostgreSQL.")

with DAG('wired_data_pipeline_docker',
         default_args=default_args,
         schedule_interval='@daily',
         catchup=False) as dag:

    run_pipeline = PythonOperator(
        task_id='fetch_transform_load',
        python_callable=fetch_and_store_data
    )