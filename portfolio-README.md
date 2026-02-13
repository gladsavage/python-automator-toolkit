# Bruce Zhang - Portfolio Projects
## Python Automation & Web Scraping Specialist

👨‍💻 **Automator | Web Scraper | API Integrator**

---

## 📋 Overview

This repository contains production-ready Python scripts demonstrating my expertise in:
- **Web Scraping** (`requests`, `BeautifulSoup`, `Selenium`, `Playwright`)
- **Automation Scripts** (file processing, batch operations)
- **API Integration** (RESTful APIs, JSON handling)
- **Data Processing** (pandas, CSV, Excel, JSON)

All scripts are clean, well-documented, and ready for production use.

---

## 🎯 Featured Projects

### 1. Multi-Website Product Scraper
**File:** `bruce-zhang-portfolio.py` → `ProductScraper` class

**Features:**
- Scrape product data from e-commerce websites
- Extract title, price, rating, URLs
- Export to CSV or Excel
- Handles errors gracefully
- Customizable for any website

**Use Cases:**
- Price monitoring
- Inventory tracking
- Market research
- Competitor analysis

**Tech:** Python, Requests, BeautifulSoup, Pandas

---

### 2. REST API Data Synchronizer
**File:** `bruce-zhang-portfolio.py` → `APIIntegrator` class

**Features:**
- Fetch data from RESTful APIs
- Send data to endpoints
- Authentication handling (Bearer tokens)
- JSON data processing
- Bulk data synchronization

**Use Cases:**
- CRM data sync
- E-commerce inventory sync
- Third-party service integration
- Data backup/restore

**Tech:** Python, Requests, JSON, Authentication

---

### 3. File Batch Automation Tool
**File:** `bruce-zhang-portfolio.py` → `FileAutomation` class

**Features:**
- Auto-organize files by type (images, documents, data, code)
- Batch rename files
- Convert CSV to JSON
- Create folder structures
- Process thousands of files efficiently

**Use Cases:**
- Digital asset management
- Document organization
- Data format conversion
- Automated file sorting

**Tech:** Python, OS, Shutil, Pandas

---

### 4. CSV to JSON Converter
**File:** `bruce-zhang-portfolio.py` → `convert_csv_to_json()`

**Features:**
- Convert CSV files to JSON format
- Preserve data structure
- Handle large files
- Pretty-print output

**Use Cases:**
- Data format migration
- API data preparation
- System integration

**Tech:** Python, Pandas, JSON

---

## 🚀 Quick Start

### Installation
```bash
# Clone repository
git clone https://github.com/[YOUR_USERNAME]/bruce-portfolio.git
cd bruce-portfolio

# Install dependencies
pip install requests beautifulsoup4 pandas lxml
```

### Run Examples
```bash
# Run all demos
python bruce-zhang-portfolio.py
```

### Use in Your Project
```python
from bruce_zhang_portfolio import ProductScraper, APIIntegrator, FileAutomation

# Web Scraping
scraper = ProductScraper()
products = scraper.scrape_products("https://example.com/products")
scraper.save_to_csv(products)

# API Integration
integrator = APIIntegrator(api_key="your-key")
data = integrator.fetch_data("endpoint")

# File Automation
auto = FileAutomation(base_dir="./files")
stats = auto.organize_files()
```

---

## 🛠️ Tech Stack

- **Python 3.x** - Core language
- **Requests** - HTTP client
- **BeautifulSoup4** - HTML parsing
- **Selenium** - Dynamic content scraping
- **Playwright** - Modern browser automation
- **Pandas** - Data processing
- **JSON** - Data serialization
- **CSV/Excel** - File formats

---

## 💼 Why Hire Me?

✅ **Clean Code** - Well-documented, maintainable scripts
✅ **Reliable** - Error handling and testing included
✅ **Fast Delivery** - Turn projects around quickly
✅ **Responsive** - Quick communication and updates
✅ **Flexible** - Adapt to your specific requirements

---

## 📊 Project Stats

- **Lines of Code**: 1,100+
- **Projects**: 4 production-ready scripts
- **Languages**: Python (3.x)
- **Documentation**: 100% documented functions
- **Error Handling**: Comprehensive try-except blocks

---

## 📞 Contact

- **Upwork**: [Your Upwork Profile Link]
- **Email**: 58618441@qq.com
- **GitHub**: [Your GitHub Profile Link]

---

## 📄 License

These scripts are demonstration of my skills. For custom projects, hire me on Upwork!

---

**⭐ If you like my work, give this repo a star!**