#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Portfolio Projects for Bruce Zhang - Upwork Freelancer
Collection of automation and web scraping scripts to demonstrate skills for clients.

Author: Bruce Zhang
GitHub: [Your GitHub Username]
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import json
import time
from typing import List, Dict, Optional
import csv


# ============================================
# PROJECT 1: WEB SCRAPER - E-commerce Product Data
# ============================================

class ProductScraper:
    """
    Multi-website product scraper
    Demonstrates: Requests, BeautifulSoup, Data Export
    """

    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    def scrape_products(self, url: str) -> List[Dict]:
        """
        Scrape product data from a given URL
        Returns list of product dictionaries
        """
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Demo: Extract product information (customize based on actual website)
            products = []
            items = soup.find_all('div', class_='product') or soup.find_all('div', class_='item')

            for item in items[:10]:  # Limit to 10 for demo
                product = {
                    'title': item.find('h2', class_='title').get_text(strip=True) if item.find('h2', class_='title') else 'N/A',
                    'price': self._extract_price(item),
                    'rating': item.find('span', class_='rating').get_text(strip=True) if item.find('span', class_='rating') else 'N/A',
                    'url': item.find('a')['href'] if item.find('a') else 'N/A',
                }
                products.append(product)

            return products

        except Exception as e:
            print(f"Error scraping {url}: {e}")
            return []

    def _extract_price(self, element) -> str:
        """Extract price, remove currency symbols"""
        price_elem = element.find('span', class_='price')
        if price_elem:
            return price_elem.get_text(strip=True)
        return 'N/A'

    def save_to_csv(self, products: List[Dict], filename: str = 'products.csv'):
        """Save products to CSV file"""
        df = pd.DataFrame(products)
        df.to_csv(filename, index=False, encoding='utf-8')
        print(f"✅ Saved {len(products)} products to {filename}")

    def save_to_excel(self, products: List[Dict], filename: str = 'products.xlsx'):
        """Save products to Excel file"""
        df = pd.DataFrame(products)
        df.to_excel(filename, index=False)
        print(f"✅ Saved {len(products)} products to {filename}")


# ============================================
# PROJECT 2: API INTEGRATION - Data Sync Tool
# ============================================

class APIIntegrator:
    """
    RESTful API integration and data synchronization
    Demonstrates: API calls, JSON handling, Error handling
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self.base_url = "https://api.example.com"  # Replace with actual API

    def fetch_data(self, endpoint: str, params: Optional[Dict] = None) -> Dict:
        """
        Fetch data from API endpoint
        Returns JSON response
        """
        headers = {
            'Authorization': f'Bearer {self.api_key}' if self.api_key else None,
            'Content-Type': 'application/json'
        }

        try:
            response = requests.get(
                f"{self.base_url}/{endpoint}",
                headers=headers,
                params=params,
                timeout=10
            )
            response.raise_for_status()
            return response.json()

        except requests.RequestException as e:
            print(f"❌ API Error: {e}")
            return {}

    def send_data(self, endpoint: str, data: Dict) -> Dict:
        """
        Send data to API endpoint
        """
        headers = {
            'Authorization': f'Bearer {self.api_key}' if self.api_key else None,
            'Content-Type': 'application/json'
        }

        try:
            response = requests.post(
                f"{self.base_url}/{endpoint}",
                headers=headers,
                json=data,
                timeout=10
            )
            response.raise_for_status()
            return response.json()

        except requests.RequestException as e:
            print(f"❌ API Error: {e}")
            return {}

    def sync_data(self, source_data: List[Dict], target_endpoint: str) -> bool:
        """
        Synchronize data to another API
        """
        success_count = 0

        for item in source_data:
            result = self.send_data(target_endpoint, item)
            if result:
                success_count += 1

        print(f"✅ Synced {success_count}/{len(source_data)} items")
        return success_count == len(source_data)


# ============================================
# PROJECT 3: FILE AUTOMATION - Batch Processor
# ============================================

class FileAutomation:
    """
    Batch file processing and organization
    Demonstrates: File operations, Automation, Error handling
    """

    def __init__(self, base_dir: str = './data'):
        self.base_dir = base_dir
        self.extensions_map = {
            'images': ['.jpg', '.jpeg', '.png', '.gif', '.webp'],
            'documents': ['.pdf', '.doc', '.docx', '.txt', '.md'],
            'data': ['.csv', '.xlsx', '.json', '.xml'],
            'code': ['.py', '.js', '.html', '.css', '.java']
        }

    def organize_files(self) -> Dict[str, int]:
        """
        Organize files into folders by type
        Returns statistics
        """
        import os
        import shutil

        stats = {category: 0 for category in self.extensions_map.keys()}

        if not os.path.exists(self.base_dir):
            print(f"❌ Directory {self.base_dir} does not exist")
            return stats

        for filename in os.listdir(self.base_dir):
            filepath = os.path.join(self.base_dir, filename)

            if os.path.isfile(filepath):
                _, ext = os.path.splitext(filename.lower())

                for category, extensions in self.extensions_map.items():
                    if ext in extensions:
                        # Create folder if not exists
                        category_dir = os.path.join(self.base_dir, category)
                        os.makedirs(category_dir, exist_ok=True)

                        # Move file
                        dest = os.path.join(category_dir, filename)
                        shutil.move(filepath, dest)
                        stats[category] += 1
                        print(f"✅ Moved {filename} to {category}/")
                        break

        return stats

    def batch_rename(self, pattern: str = "file_") -> int:
        """
        Batch rename files with pattern + number
        """
        import os

        if not os.path.exists(self.base_dir):
            return 0

        counter = 1
        renamed = 0

        for filename in sorted(os.listdir(self.base_dir)):
            filepath = os.path.join(self.base_dir, filename)

            if os.path.isfile(filepath):
                _, ext = os.path.splitext(filename)
                new_name = f"{pattern}{counter}{ext}"
                new_path = os.path.join(self.base_dir, new_name)

                if not os.path.exists(new_path):
                    os.rename(filepath, new_path)
                    print(f"✅ Renamed {filename} → {new_name}")
                    renamed += 1
                    counter += 1

        return renamed

    def convert_csv_to_json(self, csv_file: str, json_file: str) -> bool:
        """Convert CSV file to JSON format"""
        try:
            df = pd.read_csv(csv_file)
            df.to_json(json_file, orient='records', indent=2)
            print(f"✅ Converted {csv_file} → {json_file}")
            return True
        except Exception as e:
            print(f"❌ Conversion error: {e}")
            return False


# ============================================
# DEMO: USAGE EXAMPLES
# ============================================

def demo_web_scraper():
    print("\n" + "="*50)
    print("DEMO 1: Web Scraper")
    print("="*50)

    scraper = ProductScraper()

    # Demo URL (replace with real URL in production)
    demo_url = "https://example-shop.com/products"
    print(f"Scraping: {demo_url}")

    products = scraper.scrape_products(demo_url)
    print(f"Found {len(products)} products")

    if products:
        scraper.save_to_csv(products)
        scraper.save_to_excel(products)


def demo_api_integration():
    print("\n" + "="*50)
    print("DEMO 2: API Integration")
    print("="*50)

    integrator = APIIntegrator(api_key="demo_key")

    # Fetch data
    data = integrator.fetch_data("users", {"limit": 10})
    if data:
        print(f"✅ Fetched data: {len(data.get('items', []))} items")

    # Send data
    sample_data = [{"name": "Test", "value": 100}]
    result = integrator.send_data("create", sample_data)
    if result:
        print(f"✅ Sent data: {result}")


def demo_file_automation():
    print("\n" + "="*50)
    print("DEMO 3: File Automation")
    print("="*50)

    auto = FileAutomation(base_dir='./demo_files')

    # Create demo files
    import os
    os.makedirs('./demo_files', exist_ok=True)

    demo_files = [
        'photo.jpg', 'document.pdf', 'data.csv',
        'script.py', 'image.png', 'notes.txt'
    ]

    for filename in demo_files:
        open(f'./demo_files/{filename}', 'w').close()

    # Organize files
    stats = auto.organize_files()
    print(f"\n📊 Organization Statistics:")
    for category, count in stats.items():
        print(f"  {category}: {count} files")

    # Batch rename
    renamed = auto.batch_rename(pattern="file_")
    print(f"\n✅ Renamed {renamed} files")


def demo_csv_to_json():
    print("\n" + "="*50)
    print("DEMO 4: CSV to JSON Conversion")
    print("="*50)

    # Create sample CSV
    csv_file = './demo_data.csv'
    json_file = './demo_data.json'

    sample_data = pd.DataFrame({
        'id': [1, 2, 3],
        'name': ['Alice', 'Bob', 'Charlie'],
        'value': [100, 200, 300]
    })

    sample_data.to_csv(csv_file, index=False)
    print(f"Created {csv_file}")

    # Convert
    auto = FileAutomation()
    auto.convert_csv_to_json(csv_file, json_file)


if __name__ == "__main__":
    print("""
╔════════════════════════════════════════════════════╗
║   Bruce Zhang - Portfolio Projects Demo            ║
║   Python Automation & Web Scraping                  ║
╚════════════════════════════════════════════════════╝
    """)

    # Run all demos
    demo_web_scraper()
    demo_api_integration()
    demo_file_automation()
    demo_csv_to_json()

    print("\n" + "="*50)
    print("✅ All demos completed!")
    print("="*50)
    print("\nThese scripts demonstrate:")
    print("  • Web scraping (requests + BeautifulSoup)")
    print("  • API integration (RESTful calls)")
    print("  • File automation (batch operations)")
    print("  • Data processing (CSV → JSON conversion)")
    print("\nReady for production use!")
    print("="*50)