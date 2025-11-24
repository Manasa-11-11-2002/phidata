from selenium import webdriver
from datetime import datetime
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import re

def search_youtube_videos(keyword):
    search_url = f"https://www.youtube.com/results?search_query={keyword}"
    
    options = webdriver.ChromeOptions()
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    
    driver = webdriver.Chrome(options=options)
    driver.get(search_url)
    
    time.sleep(5)
    
    videos = driver.find_elements(By.CSS_SELECTOR, "a#video-title")
    results = []
    
    for video in videos[:5]:
        title = video.get_attribute("title") or "Unknown"
        video_url = video.get_attribute("href")
        
        try:
            driver.execute_script("arguments[0].click();", video)
            time.sleep(5)
            
            try:
                info_container = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, "//*[@id='info-container']"))
                )
                driver.execute_script("arguments[0].click();", info_container)
                time.sleep(3)
                
                upload_date_element = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, "//*[@id='info']/span[3]"))
                )
                upload_date = upload_date_element.text.strip()
                formatted_date = datetime.strptime(upload_date, "%b %d, %Y").strftime("%d-%m-%Y")
            except Exception as e:
                formatted_date = "N/A"
                print(f"Could not retrieve upload date: {e}")
            
            results.append({
                "title": title,
                "url": video_url,
                "upload_date": formatted_date
            })
            
            driver.back()
            time.sleep(5)
            driver.execute_script("window.scrollBy(0, -300);")
            time.sleep(5)
        except Exception as e:
            print(f"Error processing video '{title}': {e}")
            continue
    
    driver.quit()
    return results

if __name__ == "__main__":
    keyword = "React tutorial"
    videos = search_youtube_videos(keyword)
    for video in videos:
        print(video)
