# --- START OF FILE: scraper.py ---
import json
import re
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class FFXIBestiaryScraper:
    def __init__(self):
        # Configure Headless Chrome
        self.chrome_options = Options()
        self.chrome_options.add_argument("--headless")
        self.chrome_options.add_argument("--no-sandbox")
        self.chrome_options.add_argument("--disable-dev-shm-usage")

        self.driver = webdriver.Chrome(options=self.chrome_options)

        # Mapping for Rank -> Decimal for App Logic
        # Based on FFXI technical resistance tiers
        self.rank_map = {
            "Rank 1": 1.5,  "Rank 2": 1.3,  "Rank 3": 1.15,
            "Rank 4": 1.0,  "Rank 5": 0.85, "Rank 6": 0.7,
            "Rank 7": 0.6,  "Rank 8": 0.5,  "Rank 9": 0.4,
            "Rank 10": 0.3, "Rank 11": 0.25, "Absorb": -1.0
        }

    def normalize_value(self, raw_text):
        """Converts '150%', 'Rank 1', or 'Absorb' into a float multiplier."""
        clean_text = raw_text.strip()

        # 1. Check known Rank Map
        if clean_text in self.rank_map:
            return self.rank_map[clean_text]

        # 2. Check for Percentages (e.g., '150%')
        match = re.search(r"(\d+)%", clean_text)
        if match:
            return int(match.group(1)) / 100.0

        # 3. Default to Neutral (100%)
        return 1.0

    def scrape_monster(self, monster_name):
        """Scrapes a specific BG-Wiki monster page for all resistance data."""
        url = f"https://www.bg-wiki.com/ffxi/{monster_name.replace(' ', '_')}"
        print(f"Accessing: {url}")
        self.driver.get(url)

        # Wait for the main content table to load
        try:
            WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located((By.CLASS_NAME, "roundy"))
            )
        except:
            print(f"Warning: Table not found for {monster_name}")

        data = {
            "name": monster_name,
            "family": "Unknown",
            "elemental": {},
            "physical": {}
        }

        # Attempt to grab Family from the Adversary Box
        try:
            data["family"] = self.driver.find_element(By.XPATH, "//th[contains(text(), 'Family')]/following-sibling::td").text
        except:
            pass

        # Elements and Physical types to search for in tables
        elements = ["Fire", "Ice", "Wind", "Earth", "Thunder", "Water", "Light", "Dark"]
        phys_types = ["Slashing", "Piercing", "Blunt", "H2H", "Ranged"]

        # Loop through elements to find resistance ranks
        for elem in elements:
            try:
                xpath = f"//table[contains(@class, 'roundy')]//th[contains(text(), '{elem}')]/following-sibling::td"
                val = self.driver.find_element(By.XPATH, xpath).text
                data["elemental"][elem] = self.normalize_value(val)
            except:
                data["elemental"][elem] = 1.0

        # Loop through physical types
        for pt in phys_types:
            try:
                xpath = f"//table[contains(@class, 'roundy')]//th[contains(text(), '{pt}')]/following-sibling::td"
                val = self.driver.find_element(By.XPATH, xpath).text
                data["physical"][pt] = self.normalize_value(val)
            except:
                data["physical"][pt] = 1.0

        return data

    def close(self):
        self.driver.quit()

if __name__ == "__main__":
    # Test example
    scraper = FFXIBestiaryScraper()
    mob_list = ["Locus Ghost Crab", "Apex Bat"]

    final_db = {}
    for mob in mob_list:
        final_db[mob] = scraper.scrape_monster(mob)

    print(json.dumps(final_db, indent=4))

    # Save as JSON for the Swift App to import
    with open("monster_resistances.json", "w") as f:
        json.dump(final_db, f, indent=4)

    scraper.close()

# --- END OF FILE: scraper.py ---
