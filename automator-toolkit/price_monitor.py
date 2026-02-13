#!/usr/env python3
# -*- coding: utf-8 -*-
"""
Price Monitor - 多网站价格监控器
自动检测价格变化并发送通知

Author: Bruce Zhang
License: MIT
"""

import requests
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass
from pathlib import Path
import smtplib
from email.mime.text import MIMEText


@dataclass
class PriceAlert:
    """价格提醒"""
    product_name: str
    url: str
    old_price: float
    new_price: float
    change_percent: float
    timestamp: datetime
    threshold: float = 0.0  # 降价阈值


class PriceMonitor:
    """价格监控器"""

    def __init__(self, config_file: str = 'price_monitor_config.json'):
        """初始化监控器"""
        self.products = {}
        self.alerts = []
        self.config_file = config_file
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

        # 加载配置
        self.load_config()

    def add_product(self, name: str, url: str, price_selector: str,
                   alert_threshold: float = 0.0):
        """
        添加要监控的产品

        Args:
            name: 产品名称
            url: 产品页面URL
            price_selector: 价格的CSS选择器
            alert_threshold: 降价阈值（百分比，如10表示降价10%时提醒）
        """
        self.products[name] = {
            'url': url,
            'price_selector': price_selector,
            'threshold': alert_threshold,
            'current_price': None,
            'last_check': None,
            'initial_price': None
        }
        print(f"✅ 已添加产品: {name}")

    def check_price(self, name: str) -> Optional[float]:
        """
        检查单个产品价格

        Args:
            name: 产品名称

        Returns:
            当前价格或None
        """
        if name not in self.products:
            return None

        product = self.products[name]

        try:
            response = self.session.get(product['url'], timeout=10)
            response.raise_for_status()

            # 解析价格（这里简化了，实际需要根据网站调整）
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(response.content, 'html.parser')
            price_elem = soup.select_one(product['price_selector'])

            if price_elem:
                price_text = price_elem.get_text(strip=True)
                price = self._extract_price(price_text)

                if price is not None:
                    old_price = product.get('current_price')

                    # 更新价格历史
                    if product['initial_price'] is None:
                        product['initial_price'] = price

                    product['current_price'] = price
                    product['last_check'] = datetime.now().isoformat()

                    # 检查是否需要提醒
                    if old_price is not None:
                        change_percent = ((price - old_price) / old_price) * 100

                        # 降价提醒
                        if price < old_price and abs(change_percent) >= product['threshold']:
                            alert = PriceAlert(
                                product_name=name,
                                url=product['url'],
                                old_price=old_price,
                                new_price=price,
                                change_percent=change_percent,
                                timestamp=datetime.now(),
                                threshold=product['threshold']
                            )
                            self.alerts.append(alert)
                            print(f"⚠️ 降价提醒: {name} {old_price} → {price} ({change_percent:.1f}%)")

                    return price

        except Exception as e:
            print(f"❌ 检查价格失败 {name}: {e}")

        return None

    def check_all(self) -> Dict[str, float]:
        """检查所有产品价格"""
        prices = {}
        for name in self.products:
            price = self.check_price(name)
            if price is not None:
                prices[name] = price
        return prices

    def monitor_interval(self, interval_minutes: int = 60, max_hours: int = 24):
        """
        持续监控（间隔检查）

        Args:
            interval_minutes: 检查间隔（分钟）
            max_hours: 最大运行小时数
        """
        end_time = datetime.now() + timedelta(hours=max_hours)
        check_count = 0

        print(f"🚀 开始监控，每 {interval_minutes} 分钟检查一次，最多运行 {max_hours} 小时")

        while datetime.now() < end_time:
            check_count += 1
            print(f"\n📊 第 {check_count} 次检查 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

            self.check_all()
            self.save_config()

            # 检查发送提醒
            if self.alerts:
                self.send_alerts()

            # 等待下一次检查
            time.sleep(interval_minutes * 60)

        print(f"\n✅ 监控完成，共检查 {check_count} 次")

    def _extract_price(self, text: str) -> Optional[float]:
        """从文本中提取价格"""
        import re
        # 移除货币符号和逗号
        text = re.sub(r'[￥$€£¥,]', '', text)
        # 提取数字
        match = re.search(r'[\d.]+', text)
        if match:
            try:
                return float(match.group())
            except:
                return None
        return None

    def send_alerts(self):
        """发送价格提醒"""
        for alert in self.alerts:
            print(f"\n📧 价格提醒:")
            print(f"  产品: {alert.product_name}")
            print(f"  原价: ¥{alert.old_price}")
            print(f"  现价: ¥{alert.new_price}")
            print(f"  降幅: {abs(alert.change_percent):.1f}%")
            print(f"  链接: {alert.url}")

        # 清空已发送的提醒
        self.alerts = []

    def get_price_history(self, name: str) -> Optional[Dict]:
        """获取价格历史（如果保存了历史数据）"""
        # 这个功能需要实现历史数据存储
        return None

    def save_config(self):
        """保存配置"""
        config = {
            'products': self.products,
            'updated_at': datetime.now().isoformat()
        }

        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        print(f"💾 配置已保存")

    def load_config(self):
        """加载配置"""
        try:
            if Path(self.config_file).exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.products = config.get('products', {})
                    print(f"✅ 已加载 {len(self.products)} 个产品的配置")
        except Exception as e:
            print(f"⚠️ 无法加载配置: {e}")


def demo_monitor():
    """演示：价格监控"""
    monitor = PriceMonitor()

    # 添加监控产品（示例）
    # monitor.add_product(
    #     name='测试产品',
    #     url='https://example.com/product',
    #     price_selector='.price',
    #     alert_threshold=10  # 降价10%提醒
    # )

    # 检查价格
    prices = monitor.check_all()

    # 持续监控
    # monitor.monitor_interval(interval_minutes=10, max_hours=1)


if __name__ == "__main__":
    print("""
╔════════════════════════════════════════════════════╗
║       Price Monitor - 多网站价格监控器              ║
║                   Bruce Zhang                     ║
╚════════════════════════════════════════════════════╝

使用方法:

# 1. 创建监控器
monitor = PriceMonitor()

# 2. 添加要监控的产品
monitor.add_product(
    name='iPhone 15',
    url='https://example.com/iphone15',
    price_selector='.price',
    alert_threshold=10  # 降价10%提醒
)

# 3. 检查价格
prices = monitor.check_all()

# 4. 持续监控（每10分钟检查一次，最多24小时）
monitor.monitor_interval(interval_minutes=10, max_hours=24)

详细文档和示例！
    """)