import time
from bs4 import BeautifulSoup
from src.ingestion.base_scraper import BaseScraper

class NewsScraper(BaseScraper):
    def scrape_site(self, name, url):
        driver = self.get_driver() 
        results = []
        
        # CRITICAL: Prevent crash if driver failed to start
        if driver is None:
            print(f"🛑 Aborting scrape for {name}: Driver failed to initialize.")
            return results

        try:
            print(f"🌐 Navigating to {name}...")
            driver.get(url)
            time.sleep(3) # Slightly more time for heavy news sites
            
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            # Look for headers that usually contain news titles
            articles = soup.find_all(['h1', 'h2', 'h3'], limit=10)
            
            for art in articles:
                title = art.get_text().strip()
                # Try to find a link nearby
                link_element = art.find('a') or art.find_parent('a')
                article_url = link_element['href'] if link_element and link_element.has_attr('href') else url
                
                # Clean up relative URLs
                if article_url.startswith('/'):
                    from urllib.parse import urljoin
                    article_url = urljoin(url, article_url)

                if len(title) > 15: # Filter out short menu items
                    results.append({
                        "title": title,
                        "content": title, # Simplified for now
                        "url": article_url,
                        "source_name": name
                    })
            
            print(f"✅ Successfully extracted {len(results)} items from {name}")

        except Exception as e:
            print(f"⚠️ Error scraping {name}: {e}")
        finally:
            if driver:
                driver.quit()
                
        return results