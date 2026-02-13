"""
📊 自动化报表生成器
生成各类商业报表、数据汇总、分析报告
"""

import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import json
from pathlib import Path
from typing import List, Dict, Optional, Union
import locale

# 设置中文支持
try:
    locale.setlocale(locale.LC_ALL, 'zh_CN.UTF-8')
except:
    pass

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False


class ReportGenerator:
    """智能报表生成器"""

    def __init__(self, output_dir: str = "reports"):
        """
        初始化报表生成器

        Args:
            output_dir: 报表输出目录
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_sales_report(
        self,
        data: List[Dict],
        title: str = "销售报表",
        date_col: str = "date",
        amount_col: str = "amount"
    ) -> str:
        """
        生成销售趋势报表

        Args:
            data: 销售数据列表，每个元素包含日期和金额
            title: 报表标题
            date_col: 日期列名
            amount_col: 金额列名

        Returns:
            生成的报表文件路径
        """
        df = pd.DataFrame(data)
        df[date_col] = pd.to_datetime(df[date_col])
        df = df.sort_values(date_col)

        # 创建图表
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle(title, fontsize=16, fontweight='bold')

        # 1. 销售趋势图
        axes[0, 0].plot(df[date_col], df[amount_col], marker='o', linewidth=2)
        axes[0, 0].set_title('销售趋势')
        axes[0, 0].set_xlabel('日期')
        axes[0, 0].set_ylabel('金额')
        axes[0, 0].grid(True, alpha=0.3)
        plt.setp(axes[0, 0].xaxis.get_majorticklabels(), rotation=45)

        # 2. 每日月销售额
        daily_sales = df.groupby(df[date_col].dt.date)[amount_col].sum()
        axes[0, 1].bar(range(len(daily_sales)), daily_sales.values)
        axes[0, 1].set_title('每日销售分布')
        axes[0, 1].set_xlabel('日期')
        axes[0, 1].set_ylabel('总金额')
        axes[0, 1].set_xticks(range(len(daily_sales)))
        axes[0, 1].set_xticklabels([str(d) for d in daily_sales.index], rotation=45)

        # 3. 销售额分布直方图
        axes[1, 0].hist(df[amount_col], bins=20, edgecolor='black', alpha=0.7)
        axes[1, 0].set_title('销售额分布')
        axes[1, 0].set_xlabel('金额区间')
        axes[1, 0].set_ylabel('频次')
        axes[1, 0].grid(True, alpha=0.3, axis='y')

        # 4. 关键指标
        total = df[amount_col].sum()
        avg = df[amount_col].mean()
        max_val = df[amount_col].max()
        min_val = df[amount_col].min()

        stats_text = f"""
        关键指标：
        • 总销售额: ¥{total:,.2f}
        • 平均销售额: ¥{avg:,.2f}
        • 最高单笔: ¥{max_val:,.2f}
        • 最低单笔: ¥{min_val:,.2f}
        • 交易次数: {len(df)}
        """
        axes[1, 1].text(0.1, 0.5, stats_text, fontsize=12,
                        verticalalignment='center', family='monospace')
        axes[1, 1].axis('off')
        axes[1, 1].set_title('统计摘要')

        plt.tight_layout()

        # 保存图表
        chart_path = self.output_dir / f"{title}_{datetime.now().strftime('%Y%m%d')}.png"
        plt.savefig(chart_path, dpi=300, bbox_inches='tight')
        plt.close()

        # 生成 CSV 报表
        csv_path = self.output_dir / f"{title}_{datetime.now().strftime('%Y%m%d')}.csv"
        df.to_csv(csv_path, index=False, encoding='utf-8-sig')

        print(f"✅ 报表已生成：")
        print(f"  图表: {chart_path}")
        print(f"  数据: {csv_path}")

        return str(csv_path)

    def generate_comparison_report(
        self,
        data_a: List[Dict],
        data_b: List[Dict],
        label_a: str = "数据集 A",
        label_b: str = "数据集 B",
        metric_col: str = "value",
        group_col: Optional[str] = None
    ) -> str:
        """
        生成对比分析报表

        Args:
            data_a: 第一个数据集
            data_b: 第二个数据集
            label_a: 数据集A的标签
            label_b: 数据集B的标签
            metric_col: 指标列名
            group_col: 分组列名（可选）

        Returns:
            生成的报表文件路径
        """
        df_a = pd.DataFrame(data_a)
        df_b = pd.DataFrame(data_b)

        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle(f'{label_a} vs {label_b} 对比分析', fontsize=16, fontweight='bold')

        # 1. 数据分布对比（箱线图）
        data_to_plot = [df_a[metric_col].values, df_b[metric_col].values]
        axes[0, 0].boxplot(data_to_plot, labels=[label_a, label_b])
        axes[0, 0].set_title('数据分布对比')
        axes[0, 0].set_ylabel(metric_col)
        axes[0, 0].grid(True, alpha=0.3, axis='y')

        # 2. 统计对比
        stats_a = {
            '均值': df_a[metric_col].mean(),
            '中位数': df_a[metric_col].median(),
            '标准差': df_a[metric_col].std(),
            '最大值': df_a[metric_col].max(),
            '最小值': df_a[metric_col].min(),
        }
        stats_b = {
            '均值': df_b[metric_col].mean(),
            '中位数': df_b[metric_col].median(),
            '标准差': df_b[metric_col].std(),
            '最大值': df_b[metric_col].max(),
            '最小值': df_b[metric_col].min(),
        }

        x = range(len(stats_a))
        width = 0.35
        axes[0, 1].bar([i - width/2 for i in x], stats_a.values(), width, label=label_a)
        axes[0, 1].bar([i + width/2 for i in x], stats_b.values(), width, label=label_b)
        axes[0, 1].set_title('统计指标对比')
        axes[0, 1].set_xlabel('指标')
        axes[0, 1].set_ylabel('值')
        axes[0, 1].set_xticks(x)
        axes[0, 1].set_xticklabels(stats_a.keys())
        axes[0, 1].legend()
        axes[0, 1].grid(True, alpha=0.3, axis='y')

        # 3. 变化率（如果有分组）
        if group_col and group_col in df_a.columns and group_col in df_b.columns:
            grouped_a = df_a.groupby(group_col)[metric_col].sum()
            grouped_b = df_b.groupby(group_col)[metric_col].sum()
            change_rate = ((grouped_b - grouped_a) / grouped_a * 100).fillna(0)

            axes[1, 0].bar(range(len(change_rate)), change_rate.values, color=['green' if r > 0 else 'red' for r in change_rate.values])
            axes[1, 0].set_title('变化率（%）')
            axes[1, 0].set_xlabel(group_col)
            axes[1, 0].set_ylabel('变化率 (%)')
            axes[1, 0].set_xticks(range(len(change_rate)))
            axes[1, 0].set_xticklabels(change_rate.index, rotation=45)
            axes[1, 0].axhline(y=0, color='black', linestyle='-', linewidth=0.5)
            axes[1, 0].grid(True, alpha=0.3, axis='y')
        else:
            axes[1, 0].text(0.5, 0.5, '需要分组数据才能显示变化率',
                           ha='center', va='center', fontsize=14)
            axes[1, 0].axis('off')

        # 4. 汇总表格
        summary_data = {
            '指标': list(stats_a.keys()),
            label_a: [f"{v:.2f}" for v in stats_a.values()],
            label_b: [f"{v:.2f}" for v in stats_b.values()],
            '差异': [f"{(stats_b[k] - stats_a[k]):.2f}" for k in stats_a.keys()]
        }
        axes[1, 1].axis('off')
        table = axes[1, 1].table(cellText=[
            [summary_data[k][i] for k in summary_data.keys()]
            for i in range(len(summary_data['指标']))
        ], colLabels=list(summary_data.keys()), cellLoc='left', loc='center')
        table.auto_set_font_size(False)
        table.set_fontsize(10)
        table.scale(1, 2)
        axes[1, 1].set_title('汇总对比表')

        plt.tight_layout()

        # 保存
        report_path = self.output_dir / f"comparison_{datetime.now().strftime('%Y%m%d')}.png"
        plt.savefig(report_path, dpi=300, bbox_inches='tight')
        plt.close()

        print(f"✅ 对比报表已生成：{report_path}")
        return str(report_path)

    def generate_daily_summary(
        self,
        tasks: List[Dict],
        metrics: Dict[str, float],
        title: str = "每日工作摘要"
    ) -> str:
        """
        生成每日工作摘要报告

        Args:
            tasks: 任务列表，每个任务包含 name, status, time_spent
            metrics: 指标字典，如 {'完成的任务': 10, '总时长': 5.2}
            title: 报表标题

        Returns:
            生成的报表文件路径
        """
        # 创建文本报表
        report_lines = [
            f"# {title}",
            f"日期: {datetime.now().strftime('%Y年%m月%d日')}",
            "=" * 50,
            "",
            "## 📊 关键指标"
        ]
        for key, value in metrics.items():
            report_lines.append(f"• {key}: {value}")

        report_lines.extend([
            "",
            "## 📝 任务列表",
            ""
        ])

        # 按状态分组
        status_order = ['✅ 完成', '🔄 进行中', '⏳ 待办']
        for status in status_order:
            status_tasks = [t for t in tasks if t.get('status') == status]
            if status_tasks:
                report_lines.append(f"### {status}")
                for task in status_tasks:
                    time_str = f" ({task.get('time_spent', 0)}小时)" if 'time_spent' in task else ""
                    report_lines.append(f"- {task['name']}{time_str}")
                report_lines.append("")

        report_lines.extend([
            "## 💡 备注",
            "",
            f"生成时间: {datetime.now().strftime('%H:%M:%S')}"
        ])

        # 保存文本文件
        report_path = self.output_dir / f"daily_summary_{datetime.now().strftime('%Y%m%d')}.md"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report_lines))

        print(f"✅ 每日摘要已生成：{report_path}")
        return str(report_path)

    def create_custom_report(
        self,
        data: Union[pd.DataFrame, List[Dict]],
        chart_type: str = "line",
        title: str = "自定义报表",
        x_col: Optional[str] = None,
        y_col: Optional[str] = None
    ) -> str:
        """
        创建自定义报表

        Args:
            data: 数据（DataFrame 或列表）
            chart_type: 图表类型 (line, bar, pie, scatter)
            title: 报表标题
            x_col: X轴数据列名
            y_col: Y轴数据列名

        Returns:
            生成的报表文件路径
        """
        if isinstance(data, list):
            df = pd.DataFrame(data)
        else:
            df = data.copy()

        fig, ax = plt.subplots(figsize=(12, 6))

        if chart_type == "line":
            ax.plot(df[x_col] if x_col else range(len(df)), df[y_col] if y_col else df.iloc[:, 0], marker='o')
        elif chart_type == "bar":
            ax.bar(range(len(df)), df[y_col] if y_col else df.iloc[:, 0])
            if x_col:
                ax.set_xticks(range(len(df)))
                ax.set_xticklabels(df[x_col], rotation=45, ha='right')
        elif chart_type == "pie":
            ax.pie(df[y_col] if y_col else df.iloc[:, 0], labels=df[x_col] if x_col else df.index, autopct='%1.1f%%')
        elif chart_type == "scatter":
            ax.scatter(df[x_col] if x_col else df.iloc[:, 0], df[y_col] if y_col else df.iloc[:, 1])

        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        plt.tight_layout()

        # 保存
        report_path = self.output_dir / f"custom_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        plt.savefig(report_path, dpi=300, bbox_inches='tight')
        plt.close()

        print(f"✅ 自定义报表已生成：{report_path}")
        return str(report_path)


# 快速使用示例
if __name__ == "__main__":
    # 创建报表生成器
    generator = ReportGenerator()

    # 示例1：生成销售报表
    sales_data = []
    base_date = datetime(2026, 2, 1)
    for i in range(10):
        sales_data.append({
            'date': (base_date + timedelta(days=i)).strftime('%Y-%m-%d'),
            'amount': 1000 + i * 200 + (i % 3) * 500
        })

    generator.generate_sales_report(sales_data, "模拟销售数据")

    # 示例2：生成对比报表
    data_a = [
        {'value': 85, 'category': 'A'},
        {'value': 72, 'category': 'B'},
        {'value': 90, 'category': 'C'},
    ]
    data_b = [
        {'value': 78, 'category': 'A'},
        {'value': 80, 'category': 'B'},
        {'value': 85, 'category': 'C'},
    ]
    generator.generate_comparison_report(data_a, data_b, "一月", "二月", "value", "category")

    # 示例3：生成每日摘要
    tasks = [
        {'name': '完成爬虫工具', 'status': '✅ 完成', 'time_spent': 2.5},
        {'name': '写README文档', 'status': '✅ 完成', 'time_spent': 1.0},
        {'name': '测试API连接器', 'status': '🔄 进行中', 'time_spent': 0.5},
        {'name': '录制Demo视频', 'status': '⏳ 待办'},
    ]
    metrics = {'完成的任务': 2, '总时长': 4.0, '进行中': 1, '待办': 1}
    generator.generate_daily_summary(tasks, metrics)

    print("\n🎉 所有报表生成完成！")