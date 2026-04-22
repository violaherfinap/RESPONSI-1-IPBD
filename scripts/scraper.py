import json
import time
import os
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)
JSON_PATH = os.path.join(DATA_DIR, "articles.json")

def scrape_wired():
    options = webdriver.ChromeOptions()
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    driver = webdriver.Chrome(options=options)
    
    print("Membuka browser...")
    # KITA UBAH URL-NYA KE HALAMAN KATEGORI AGAR LEBIH BANYAK BERITA
    driver.get("https://www.wired.com/category/science/")
    
    time.sleep(5) 
    
    articles_data = []
    
    print("Melakukan scrolling...")
    # KITA PERBANYAK SCROLL MENJADI 25 KALI
    for i in range(25):
        driver.execute_script("window.scrollBy(0, 1500);")
        time.sleep(2.5) # Jeda sedikit lebih lama agar gambar dan teks termuat
        print(f"Scroll ke-{i+1} selesai...")
        
    articles = driver.find_elements(By.CSS_SELECTOR, "div[class*='SummaryItemWrapper']")
    
    print(f"Ditemukan total {len(articles)} kandidat artikel. Mulai ekstraksi...")

    for article in articles:
        if len(articles_data) >= 50:
            break # Berhenti pas di angka 50 sesuai target
            
        try:
            try:
                title = article.find_element(By.CSS_SELECTOR, "h3").text
            except:
                title = article.find_element(By.CSS_SELECTOR, "h2").text
                
            url = article.find_element(By.CSS_SELECTOR, "a").get_attribute("href")
            
            try:
                description = article.find_element(By.CSS_SELECTOR, "div[class*='SummaryItemDek']").text
            except:
                description = ""
                
            try:
                author_text = article.find_element(By.CSS_SELECTOR, "span[class*='BylineName']").text
                author = f"By{author_text}"
            except:
                author = "ByUnknown"
                
            if title and url:
                articles_data.append({
                    "title": title,
                    "url": url,
                    "description": description,
                    "author": author,
                    "scraped_at": datetime.now().isoformat(),
                    "source": "Wired.com"
                })
        except Exception:
            continue

    driver.quit()
    
    output = {
        "session_id": f"wired_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "timestamp": datetime.now().isoformat(),
        "articles_count": len(articles_data),
        "articles": articles_data
    }
    
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=4)
        
    print(f"Selesai dan berhasil menyimpan {len(articles_data)} artikel di folder data.")

if __name__ == "__main__":
    scrape_wired()