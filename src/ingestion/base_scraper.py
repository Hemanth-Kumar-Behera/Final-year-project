import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service # Critical Import

class BaseScraper:
    def __init__(self):
        self.options = Options()
        self.options.add_argument("--headless=new")
        self.options.add_argument("--disable-gpu")
        self.options.add_argument("--no-sandbox")
        self.options.add_argument("--disable-dev-shm-usage")
        self.options.add_argument("--window-size=1920,1080")
        self.options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36")
        
        # Explicitly set the Chrome binary path for CSM students/devs
        chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        if os.path.exists(chrome_path):
            self.options.binary_location = chrome_path

    def get_driver(self):
        # The exact path from your folder
        driver_path = r"C:\Users\heman\OneDrive\Desktop\News-lens-pro\chromedriver.exe"
        
        try:
            print(f"🚀 BEAST START: Pointing to {driver_path}")
            service = Service(executable_path=driver_path)
            driver = webdriver.Chrome(service=service, options=self.options)
            return driver
        except Exception as e:
            print(f"❌ BEAST ERROR: Manual launch failed: {e}")
            # Fallback: Just try to launch if it's in your PATH
            try:
                return webdriver.Chrome(options=self.options)
            except:
                return None