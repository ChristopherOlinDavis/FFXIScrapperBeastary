# FFXI Bestiary Scraper

A headless Python scraper that extracts monster resistance data from BG-Wiki for use with FFXI Skillchain planning applications.

## Overview

This scraper extracts physical and elemental resistance data from BG-Wiki monster pages and converts them into normalized decimal multipliers that can be used for skillchain damage calculations.

## Features

- **Headless Chrome scraping** - Runs without a GUI using Selenium
- **Resistance normalization** - Converts FFXI resistance ranks (Rank 1-11, Absorb) to decimal multipliers
- **Percentage handling** - Processes percentage-based resistances (e.g., 150% → 1.5)
- **JSON output** - Exports data in a format ready for Swift/iOS app consumption

## Resistance Mapping

The scraper uses the following FFXI technical resistance tier mappings:

| Rank | Multiplier | Meaning |
|------|------------|---------|
| Rank 1 | 1.5 | Very Weak (150% damage) |
| Rank 2 | 1.3 | Weak (130% damage) |
| Rank 3 | 1.15 | Slightly Weak (115% damage) |
| Rank 4 | 1.0 | Neutral (100% damage) |
| Rank 5 | 0.85 | Slightly Resistant (85% damage) |
| Rank 6 | 0.7 | Resistant (70% damage) |
| Rank 7 | 0.6 | Very Resistant (60% damage) |
| Rank 8 | 0.5 | Highly Resistant (50% damage) |
| Rank 9 | 0.4 | Extremely Resistant (40% damage) |
| Rank 10 | 0.3 | Nearly Immune (30% damage) |
| Rank 11 | 0.25 | Almost No Damage (25% damage) |
| Absorb | -1.0 | Absorbs damage (heals monster) |

## Installation

### Prerequisites

- Python 3.7+
- Chrome/Chromium browser installed
- ChromeDriver (automatically managed by webdriver-manager)

### Setup

1. Clone this repository:
```bash
git clone <repository-url>
cd FFXIScrapperBeastary
```

2. Create a virtual environment (recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Run the scraper with the default test monsters:

```bash
python scraper.py
```

This will scrape "Locus Ghost Crab" and "Apex Bat" and output the results to `monster_resistances.json`.

### Custom Monster List

Modify the `mob_list` in `scraper.py`:

```python
if __name__ == "__main__":
    scraper = FFXIBestiaryScraper()
    mob_list = ["Your Monster Name", "Another Monster"]

    final_db = {}
    for mob in mob_list:
        final_db[mob] = scraper.scrape_monster(mob)

    # ... rest of code
```

### Programmatic Usage

```python
from scraper import FFXIBestiaryScraper

scraper = FFXIBestiaryScraper()
monster_data = scraper.scrape_monster("Behemoth")
print(monster_data)
scraper.close()
```

## Output Format

The scraper generates JSON in the following format:

```json
{
    "Monster Name": {
        "name": "Monster Name",
        "family": "Monster Family",
        "elemental": {
            "Fire": 1.5,
            "Ice": 0.7,
            "Wind": 1.0,
            "Earth": 1.0,
            "Thunder": 0.4,
            "Water": 1.3,
            "Light": 1.0,
            "Dark": 1.0
        },
        "physical": {
            "Slashing": 1.0,
            "Piercing": 0.85,
            "Blunt": 1.15,
            "H2H": 1.0,
            "Ranged": 1.0
        }
    }
}
```

## Integration with Skillchain Planner

### Multi-Element Skillchains

For skillchains that involve multiple elements (e.g., Fragmentation = Thunder + Wind):

1. Your app should retrieve both elemental resistance values
2. The game engine uses the **lower resistance** (higher multiplier) for damage calculation
3. Example: If Thunder = 0.4 and Wind = 1.0, use Wind (1.0) for damage calculation

### Physical Damage Optimization

For weapon-based attacks:

1. Check the `physical` resistance for the weapon type
2. If the multiplier is < 1.0, warn the user that the weapon is inefficient
3. Example: Piercing = 0.7 means polearms/daggers deal only 70% damage

## Troubleshooting

### ChromeDriver Issues

If you encounter ChromeDriver errors:

```bash
# Install webdriver-manager to automatically manage ChromeDriver
pip install webdriver-manager
```

Or manually specify the ChromeDriver path in `scraper.py`:

```python
from selenium.webdriver.chrome.service import Service
service = Service('/path/to/chromedriver')
self.driver = webdriver.Chrome(service=service, options=self.chrome_options)
```

### Timeout Issues

If scraping is slow or timing out:

1. Increase the WebDriverWait timeout in `scraper.py` (default is 5 seconds)
2. Check your internet connection
3. Verify the monster name matches the BG-Wiki page title exactly

### Missing Data

If some resistances show as 1.0 (neutral):

- The monster page may not have complete resistance data
- The HTML structure may have changed (requires XPath updates)
- The resistance may genuinely be neutral

## Resources

- [BG-Wiki FFXI Database](https://www.bg-wiki.com/ffxi/Main_Page)
- [FFXI Skillchain Guide](https://www.bg-wiki.com/ffxi/Skillchain)
- [Selenium Documentation](https://selenium-python.readthedocs.io/)

## License

MIT License - Feel free to use this for your FFXI projects!

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.
