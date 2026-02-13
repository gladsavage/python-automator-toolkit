"""
📊 示例5：自动化报表生成
自动生成商业分析报表

场景：
- 销售数据分析
- 月度工作总结
- 项目进度报告
- 绩效对比分析
"""

from report_generator import ReportGenerator
import pandas as pd
from datetime import datetime, timedelta

# 创建报表生成器
generator = ReportGenerator()

print("📊 开始生成报表...")

# ===== 场景1: 销售报表 =====
print("\n" + "="*50)
print("📈 场景1：销售数据分析报表")
print("="*50)

# 模拟销售数据
sales_data = []
base_date = datetime(2026, 2, 1)
for i in range(14):
    sales_data.append({
        'date': (base_date + timedelta(days=i)).strftime('%Y-%m-%d'),
        'amount': 8500 + i * 300 + (i % 4) * 800 + (i % 3) * 1200,
        'orders': 25 + i * 2 + (i % 5) * 5
    })

sales_csv = generator.generate_sales_report(
    data=sales_data,
    title="2026年2月销售报表",
    date_col='date',
    amount_col='amount'
)
print(f"✅ 销售报表已生成: {sales_csv}")


# ===== 场景2: 对比分析报表 =====
print("\n" + "="*50)
print("📈 场景2：一月 vs 二月 业绩对比")
print("="*50)

# 一月数据
jan_data = [
    {'value': 45000, 'category': '销售额'},
    {'value': 120, 'category': '新客户'},
    {'value': 350, 'category': '订单数'},
    {'value': 4.2, 'category': 'NPS评分'},
]

# 二月数据
feb_data = [
    {'value': 52000, 'category': '销售额'},
    {'value': 145, 'category': '新客户'},
    {'value': 410, 'category': '订单数'},
    {'value': 4.5, 'category': 'NPS评分'},
]

comparison_path = generator.generate_comparison_report(
    data_a=jan_data,
    data_b=feb_data,
    label_a="一月",
    label_b="二月",
    metric_col='value',
    group_col='category'
)
print(f"✅ 对比报表已生成: {comparison_path}")


# ===== 场景3: 每日工作总结 =====
print("\n" + "="*50)
print("📅 场景3：每日工作总结")
print("="*50)

# 模拟任务数据
tasks = [
    {'name': '完成爬虫工具开发', 'status': '✅ 完成', 'time_spent': 3.5},
    {'name': '编写用户文档', 'status': '✅ 完成', 'time_spent': 1.5},
    {'name': '修复API连接Bug', 'status': '✅ 完成', 'time_spent': 1.0},
    {'name': '优化价格监控算法', 'status': '🔄 进行中', 'time_spent': 2.0},
    {'name': '录制Demo视频', 'status': '⏳ 待办'},
    {'name': '发布到GitHub', 'status': '⏳ 待办'},
]

# 关键指标
metrics = {
    '完成任务数': 3,
    '进行中': 1,
    '待办': 2,
    '总工作时长': '8.0小时',
    '效率评估': '高'
}

summary_path = generator.generate_daily_summary(
    tasks=tasks,
    metrics=metrics,
    title="开发工作日报 - 2026-02-12"
)
print(f"✅ 工作总结已生成: {summary_path}")


# ===== 场景4: 自定义报表 =====
print("\n" + "="*50)
print("📈 场景4：自定义关键指标监控")
print("="*50)

# 创建自定义图表数据
kpi_data = pd.DataFrame({
    'metric': ['GMV', '订单数', '转化率', '客单价', '复购率'],
    'value': [52000, 410, 3.2, 126.8, 28.5],
    'target': [50000, 400, 3.0, 120.0, 25.0],
    'unit': ['元', '个', '%', '元', '%']
})

print("关键指标:")
for idx, row in kpi_data.iterrows():
    reach_rate = (row['value'] / row['target'] * 100) if row['target'] > 0 else 0
    status = "✅ 达标" if row['value'] >= row['target'] else "⚠️ 未达标"
    print(f"  {row['metric']}: {row['value']}{row['unit']} "
          f"(目标: {row['target']}{row['unit']}, 达成率: {reach_rate:.1f}%) {status}")

# 生成达标率图表
kpi_data['reach_rate'] = kpi_data['value'] / kpi_data['target'] * 100

custom_path = generator.create_custom_report(
    data=kpi_data,
    chart_type='bar',
    title="关键指标达标率 (%)",
    x_col='metric',
    y_col='reach_rate'
)
print(f"✅ KPI图表已生成: {custom_path}")


# ===== 场景5: 团队绩效对比 =====
print("\n" + "="*50)
print("👥 场景5：团队绩效对比分析")
print("="*50)

# 团队成员数据
team_member_a = [
    {'task': '代码审查', 'time': 8.0, 'completed': 15},
    {'task': '功能开发', 'time': 12.0, 'completed': 8},
    {'task': 'Bug修复', 'time': 3.5, 'completed': 5}
]

team_member_b = [
    {'task': '代码审查', 'time': 6.0, 'completed': 12},
    {'task': '功能开发', 'time': 15.0, 'completed': 10},
    {'task': 'Bug修复', 'time': 2.5, 'completed': 4}
]

# 转换为DataFrame
df_a = pd.DataFrame(team_member_a)
df_b = pd.DataFrame(team_member_b)

# 计算效率（完成的任务数/工作时间）
df_a['efficiency'] = df_a['completed'] / df_a['time']
df_b['efficiency'] = df_b['completed'] / df_b['time']

# 整合数据
team_comparison_data = pd.DataFrame({
    'task': df_a['task'],
    'member_a_efficiency': df_a['efficiency'],
    'member_b_efficiency': df_b['efficiency'],
    'member_a_tasks': df_a['completed'],
    'member_b_tasks': df_b['completed']
})

team_chart_path = generator.create_custom_report(
    data=team_comparison_data,
    chart_type='line',
    title="团队成员效率对比",
    x_col='task',
    y_col='member_a_efficiency'  # 实际应用中需要调整
)
print(f"✅ 团队对比图已生成: {team_chart_path}")

# 团队绩效CSV
team_comparison_data.to_csv('team_performance.csv', index=False, encoding='utf-8-sig')
print("✅ 绩效数据已保存: team_performance.csv")


print("\n" + "="*50)
print("🎉 所有报表生成完成！")
print("="*50)
print("\n📁 生成的文件：")
print("  - 某日期/sales_report_YYYYMMDD.csv")
print("  - 某日期/sales_report_YYYYMMDD.png")
print("  - 某日期/comparison_YYYYMMDD.png")
print("  - 某日期/daily_summary_YYYYMMDD.md")
print("  - 某日期/custom_YYYYMMDD_HHMMSS.png")
print("  - 某日期/team_performance.csv")
print("\n💡 高级用法：")
print("  1. 计划任务：每天自动生成报表并发送邮件")
print("  2. 实时监控：结合价格监控器，价格变化时自动触发报表更新")
print("  3. 数据大屏：使用这些图表构建实时监控大屏")
print("  4. 定期汇报：每周/每月自动生成团队/部门总结报告")