"""
🛒 示例1：电商网站商品爬虫
爬取电商网站商品信息，保存到CSV

场景：
- 竞品价格监控
- 商品数据采集
- 市场价格调研
"""

from universal_scraper import UniversalScraper
import pandas as pd

# 创建爬虫实例
scraper = UniversalScraper()

# 爬取商品列表
print("🔍 开始爬取商品信息...")

products = scraper.scrape_list(
    url='https://example.com/products',  # 替换为实际URL
    item_selector='.product-item',
    selectors={
        'title': '.product-title',       # 商品标题选择器
        'price': '.product-price',       # 商品价格选择器
        'rating': '.product-rating',     # 商品评分
        'reviews': '.review-count',      # 评论数
        'image': '.product-img',         # 图片URL
        'link': '.product-link'          # 商品链接
    },
    max_pages=5  # 最多爬取5页
)

# 数据清洗和增强
df = pd.DataFrame(products)

# 转换价格格式（去除货币符号）
df['price'] = df['price'].str.replace('¥', '').str.replace(',', '').astype(float)

# 提取评论数
df['reviews'] = df['reviews'].str.extract(r'(\d+)').fillna(0).astype(int)

# 按价格排序
df = df.sort_values('price')

# 保存数据
output_file = 'products_data.csv'
df.to_csv(output_file, index=False, encoding='utf-8-sig')

print(f"✅ 爬取完成！")
print(f"   共爬取 {len(df)} 个商品")
print(f"   价格范围: ¥{df['price'].min():,.2f} - ¥{df['price'].max():,.2f}")
print(f"   平均价格: ¥{df['price'].mean():,.2f}")
print(f"   数据已保存到: {output_file}")

# 可选：导出到价格监控器
print("\n💡 可选：添加到价格监控...")
from price_monitor import PriceMonitor

monitor = PriceMonitor()
for idx, row in df.head(10).iterrows():  # 只添加前10个
    monitor.add_product(
        name=row['title'],
        url=row['link'],
        price_selector='.product-price',
        current_price=row['price'],
        alert_threshold=0.1  # 10%降价提醒
    )

print("✅ 前10个商品已添加到监控队列！")