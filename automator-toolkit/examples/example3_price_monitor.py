"""
💰 示例3：价格监控与提醒
持续监控商品价格，降价时自动提醒

场景：
- 电商购物省钱
- 投资产品价格跟踪
- 供应链成本监控
"""

from price_monitor import PriceMonitor
import time

# 创建监控器
monitor = PriceMonitor()

print("💰 开始设置价格监控...")

# 1. 添加要监控的商品
print("\n📦 添加监控商品...")

# 商品1：iPhone 15
monitor.add_product(
    name='iPhone 15',
    url='https://example.com/iphone15',
    price_selector='.price',
    current_price=6999,
    alert_threshold=0.15,  # 降价15%时提醒
    notes='目标价格：¥6000以下'
)

# 商品2：AirPods Pro
monitor.add_product(
    name='AirPods Pro',
    url='https://example.com/airpods',
    price_selector='.price',
    current_price=1899,
    alert_threshold=0.10,  # 降价10%时提醒
    notes='目标价格：¥1600以下'
)

# 商品3：机械键盘
monitor.add_product(
    name='Keychron K2',
    url='https://example.com/keychron-k2',
    price_selector='.product-price',
    current_price=498,
    alert_threshold=0.20,  # 降价20%时提醒
    notes='目标价格：¥400以下'
)

print(f"✅ 已添加 {len(monitor.products)} 个商品到监控队列")

# 2. 显示监控列表
print("\n📋 监控列表：")
for i, product in enumerate(monitor.products, 1):
    print(f"{i}. {product['name']}")
    print(f"   当前价格: ¥{product['current_price']:,.2f}")
    print(f"   提醒阈值: {product['alert_threshold']*100}%")
    print(f"   目标价格: ¥{product['current_price']*(1-product['alert_threshold']):,.2f}")
    print(f"   备注: {product.get('notes', '')}")
    print()

# 3. 检查当前价格
print("🔍 检查当前价格...")
results = monitor.check_all()
for result in results:
    if result.has_discount():
        print(f"🎉 {result['name']} 降价了！")
        print(f"   原价: ¥{result['original_price']:,.2f}")
        print(f"   现价: ¥{result['current_price']:,.2f}")
        print(f"   降幅: {result['discount_percent']:.1f}%")
        print()
    else:
        print(f"ℹ️  {result['name']}: ¥{result['current_price']:,.2f}（未降价）")

# 4. 导出监控历史
print("\n💾 导出监控历史...")
df = monitor.export_history('price_history.csv')
print(f"✅ 历史数据已保存: price_history.csv")

# 5. 持续监控（可选）
print("\n⚡ 进入持续监控模式...")
print("   每10分钟检查一次价格，按 Ctrl+C 停止")
print()

try:
    while True:
        # 检查价格
        results = monitor.check_all()

        # 检查是否有降价
        alerts = [r for r in results if r.has_discount()]

        if alerts:
            print(f"\n🔔 [{time.strftime('%Y-%m-%d %H:%M:%S')}] 价格提醒！")
            for alert in alerts:
                print(f"🎉 {alert['name']} 降价 {alert['discount_percent']:.1f}%！")
                print(f"   现价: ¥{alert['current_price']:,.2f}")
                print(f"   链接: {alert['url']}")
                print()
        else:
            print(f"✅ [{time.strftime('%Y-%m-%d %H:%M:%S')}] 所有商品价格正常")

        # 等待10分钟
        time.sleep(600)

except KeyboardInterrupt:
    print("\n\n👋 监控已停止")

print(f"\n📊 监控统计：")
print(f"   总检查次数: {monitor.check_count}")
print(f"   发现降价: {monitor.alert_count} 次")
print(f"   平均检查间隔: 10分钟")