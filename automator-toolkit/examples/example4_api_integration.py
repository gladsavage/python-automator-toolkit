"""
🔗 示例4：API 数据集成
自动化调用多个 API，整合数据

场景：
- 多平台数据同步
- 自动化报表生成
- 数据抓取和转换
"""

from api_connector import APIConnector
from price_monitor import PriceMonitor
import pandas as pd

print("🔗 开始 API 数据集成...")

# 1. 创建 API 连接器
print("\n🔌 连接各个 API...")

# 示例A1: 天气 API
weather_api = APIConnector(
    base_url='https://api.openweathermap.org/data/2.5',
    api_key='your_api_key_here'  # 替换为实际API key
)

# 示例A2: 电商 API
ecommerce_api = APIConnector(
    base_url='https://api.example.com',
    api_key='your_api_key_here',
    headers={'Content-Type': 'application/json'}
)

# 示例A3: 数据分析 API
analytics_api = APIConnector(
    base_url='https://analytics.example.com/api',
    api_key='your_api_key_here'
)

print("✅ API 连接器就绪")

# 2. 获取天气数据
print("\n🌤️  获取天气数据...")
response = weather_api.get(
    '/weather',
    params={
        'q': 'Beijing',
        'appid': 'your_api_key',
        'units': 'metric'
    }
)

if response.success:
    weather_data = response.data
    print(f"   温度: {weather_data['main']['temp']}°C")
    print(f"   湿度: {weather_data['main']['humidity']}%")
    print(f"   天气: {weather_data['weather'][0]['description']}")
else:
    print(f"   ❌ 获取失败: {response.error}")

# 3. 获取电商产品数据
print("\n🛒 获取电商产品列表...")
products_response = ecommerce_api.get(
    '/products',
    params={
        'page': 1,
        'limit': 50,
        'category': 'electronics'
    }
)

if products_response.success:
    products = products_response.data['items']
    print(f"   获取到 {len(products)} 个产品")

    # 提取价格数据
    prices = [p['price'] for p in products]
    avg_price = sum(prices) / len(prices)
    print(f"   平均价格: ¥{avg_price:,.2f}")
else:
    print(f"   ❌ 获取失败: {products_response.error}")

# 4. 获取分析数据
print("\n📊 获取分析数据...")
analytics_response = analytics_api.get(
    '/reports/daily',
    params={'date': '2026-02-12'}
)

if analytics_response.success:
    analytics_data = analytics_response.data
    print(f"   访问量: {analytics_data['visits']}")
    print(f"   转化率: {analytics_data['conversion_rate']}%")
    print(f"   收入: ¥{analytics_data['revenue']:,.2f}")
else:
    print(f"   ❌ 获取失败: {analytics_response.error}")

# 5. 整合数据到 DataFrame
print("\n💾 整合数据...")
integrated_data = {
    '天气': {
        '温度': weather_data['main']['temp'] if 'weather_data' in locals() else None,
        '湿度': weather_data['main']['humidity'] if 'weather_data' in locals() else None
    },
    '电商': {
        '产品数': len(products) if 'products' in locals() else 0,
        '平均价格': avg_price if 'avg_price' in locals() else None
    },
    '分析': {
        '访问量': analytics_data['visits'] if 'analytics_data' in locals() else None,
        '转化率': analytics_data['conversion_rate'] if 'analytics_data' in locals() else None
    }
}

df = pd.DataFrame.from_dict(integrated_data, orient='index').T
df.to_csv('api_integration_report.csv', encoding='utf-8-sig')
print("✅ 数据已保存到 api_integration_report.csv")

# 6. 使用报表生成器生成可视化报表
print("\n📊 生成可视化报表...")
from report_generator import ReportGenerator

report_gen = ReportGenerator()

# 创建自定义报表
chart_data = pd.DataFrame({
    '指标': ['产品数', '访问量', '转化率'],
    '值': [len(products) if 'products' in locals() else 0,
           analytics_data['visits'] if 'analytics_data' in locals() else 0,
           analytics_data['conversion_rate'] if 'analytics_data' in locals() else 0]
})

report_gen.create_custom_report(
    data=chart_data,
    chart_type='bar',
    title="API 数据集成报告",
    x_col='指标',
    y_col='值'
)

print("✅ 报表已生成")

# 7. 批量 API 调用（示例）
print("\n🔄 批量调用 API...")
product_ids = [1, 2, 3, 4, 5]
batch_results = []

for product_id in product_ids:
    response = ecommerce_api.get(f'/products/{product_id}')
    if response.success:
        batch_results.append(response.data)

print(f"✅ 批量获取完成，共 {len(batch_results)} 个产品")
print("💡 提示：使用 connector.batch_requests() 可以并发调用，提升效率")

print("\n🎉 API 数据集成完成！")
print("💡 实际使用时：")
print("   1. 替换 API endpoint 和 API key")
print("   2. 根据实际 API 响应结构调整字段访问")
print("   3. 添加错误处理和重试逻辑")
print("   4. 定期运行实现自动化同步")