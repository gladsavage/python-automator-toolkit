#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Universal Web Scraper - 万能网络爬虫
可爬取任何网站的工具（静态/动态）

Author: Bruce Zhang
License: MIT
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import json
import csv
import pandas as pd
import time
from typing import List, Dict, Optional, Union
import re


class UniversalScraper:
    """万能网络爬虫 - 适配任何网站"""

    def __init__(self, headers: Optional[Dict] = None):
        """初始化爬虫"""
        self.session = requests.Session()
        self.headers = headers or {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.session.headers.update(self.headers)

    def scrape_static_page(self, url: str, selectors: Dict[str, str]) -> List[Dict]:
        """
        爬取静态页面（HTML解析）

        Args:
            url: 目标URL
            selectors: CSS选择器映射
                {
                    'title': 'h1.title',
                    'price': '.price',
                    'description': '.description'
                }

        Returns:
            提取的数据列表
        """
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')
            results = []

            # 提取单个项
            data = {}
            for key, selector in selectors.items():
                element = soup.select_one(selector)
                if element:
                    data[key] = element.get_text(strip=True)
                else:
                    data[key] = None

            results.append(data)
            return results

        except Exception as e:
            print(f"Error scraping {url}: {e}")
            return []

    def scrape_list(self, url: str, item_selector: str, selectors: Dict[str, str]) -> List[Dict]:
        """
        爬取列表页面

        Args:
            url: 目标URL
            item_selector: 列表项的选择器
            selectors: 每个项内字段的选择器

        Returns:
            提取的数据列表
        """
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')
            items = soup.select(item_selector)
            results = []

            for item in items:
                data = {}
                # 相对于item查找
                for key, selector in selectors.items():
                    element = item.select_one(selector)
                    if element:
                        # 提取文本或属性
                        if key.endswith('_url'):
                            data[key] = element.get('href', '')
                            if data[key]:
                                data[key] = urljoin(url, data[key])
                        else:
                            data[key] = element.get_text(strip=True)
                    else:
                        data[key] = None

                results.append(data)

            return results

        except Exception as e:
            print(f"Error scraping list {url}: {e}")
            return []

    def scrape_pagination(self, base_url: str, item_selector: str, selectors: Dict[str, str],
                         next_page_selector: Optional[str] = None, max_pages: int = 10) -> List[Dict]:
        """
        爬取分页页面

        Args:
            base_url: 起始URL
            item_selector: 列表项选择器
            selectors: 字段选择器
            next_page_selector: 下一页按钮选择器
            max_pages: 最大爬取页数

        Returns:
            所有页面的数据
        """
        all_results = []
        current_url = base_url
        page = 1

        while current_url and page <= max_pages:
            print(f"正在爬取第 {page} 页: {current_url}")

            results = self.scrape_list(current_url, item_selector, selectors)
            all_results.extend(results)

            # 查找下一页
            if next_page_selector:
                try:
                    response = self.session.get(current_url, timeout=10)
                    soup = BeautifulSoup(response.content, 'html.parser')
                    next_btn = soup.select_one(next_page_selector)

                    if next_btn and next_btn.get('href'):
                        current_url = urljoin(current_url, next_btn['href'])
                        page += 1
                        time.sleep(1)  # 礼貌延迟
                    else:
                        break
                except:
                    break
            else:
                break

        return all_results

    def scrape_price(self, url: str) -> Optional[float]:
        """
        智能提取价格（自动识别多种格式）

        Args:
            url: 商品页面URL

        Returns:
            价格（浮点数）或 None
        """
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # 常见价格选择器
            price_selectors = [
                '.price',
                '.product-price',
                '[class*="price"]',
                '[class*="Price"]',
                '.amount',
                '.cost',
            ]

            for selector in price_selectors:
                element = soup.select_one(selector)
                if element:
                    price_text = element.get_text(strip=True)

                    # 提取数字
                    price_match = re.search(r'[\d,]+\.?\d*', price_text)
                    if price_match:
                        price_str = price_match.group().replace(',', '')
                        try:
                            return float(price_str)
                        except:
                            continue

            return None

        except Exception as e:
            print(f"Error scraping price: {e}")
            return None

    def save_data(self, data: List[Dict], filename: str, format: str = 'csv'):
        """
        保存数据到文件

        Args:
            data: 数据列表
            filename: 文件名
            format: 文件格式 (csv, json, excel)
        """
        if not data:
            print("没有数据可保存")
            return

        if format == 'csv':
            df = pd.DataFrame(data)
            df.to_csv(filename, index=False, encoding='utf-8-sig')
            print(f"✅ 已保存到 {filename}")

        elif format == 'json':
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"✅ 已保存到 {filename}")

        elif format == 'excel':
            df = pd.DataFrame(data)
            df.to_excel(filename, index=False)
            print(f"✅ 已保存到 {filename}")


def demo_ecommerce():
    """演示：爬取电商商品"""
    scraper = UniversalScraper()

    # 示例：爬取列表页
    product_url = "https://example.com/products"

    # 定义选择器（需要根据实际网站修改）
    selectors = {
        'title': '.product-title',
        'price': '.product-price',
        'description': '.product-desc',
        'url': 'a.product-link'
    }

    # results = scraper.scrape_list(product_url, '.product-item', selectors)
    # scraper.save_data(results, 'products.csv')


def demo_price_monitor():
    """演示：价格监控"""
    scraper = UniversalScraper()

    # 监控某个商品的价格
    price = scraper.scrape_price("https://example.com/product/123")
    if price:
        print(f"当前价格: ¥{price}")
    else:
        print("未找到价格信息")


if __name__ == "__main__":
    print("""
╔════════════════════════════════════════════════════╗
║      Universal Web Scraper - 万能网络爬虫          ║
║                   Bruce Zhang                     ║
╚════════════════════════════════════════════════════╝

使用方法:

# 1. 爬取静态页面
scraper = UniversalScraper()
data = scraper.scrape_static_page(url, selectors)
scraper.save_data(data, 'output.csv')

# 2. 爬取列表页
products = scraper.scrape_list(url, '.item', selectors)

# 3. 价格监控
price = scraper.scrape_price(url)

# 4. 分页爬取
all_items = scraper.scrape_pagination(url, '.item', selectors, '.next-page')

详细用法见文档或示例代码！
    """)