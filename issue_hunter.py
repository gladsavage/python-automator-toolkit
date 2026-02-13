"""
🎯 GitHub Issue Hunter - 自动化寻找和提交PR
通过GitHub API寻找合适的Issues，自动创建PR回复

使用场景：
- Issue Hunter策略执行
- 建立技术声誉
- 获得外包机会
"""

import requests
import json
from datetime import datetime
import time


class IssueHunter:
    """GitHub Issue 狩猎者"""

    def __init__(self):
        self.base_url = "https://api.github.com"
        self.headers = {
            "Accept": "application/vnd.github.v3+json",
        }
        self.issues_found = []
        self.contributed_repos = []

    def search_issues(
        self,
        query="label:'good first issue' language:python stars:>100 is:issue is:open",
        sort="updated",
        order="desc",
        per_page=20
    ):
        """
        搜索GitHub Issues

        Args:
            query: GitHub搜索查询
            sort: 排序方式
            order: 排序顺序
            per_page: 每页结果数

        Returns:
            Issues列表
        """
        url = f"{self.base_url}/search/issues"
        params = {
            "q": query,
            "sort": sort,
            "order": order,
            "per_page": per_page
        }

        response = requests.get(url, headers=self.headers, params=params)

        if response.status_code == 200:
            data = response.json()
            self.issues_found = data.get("items", [])
            return self.issues_found
        else:
            print(f"❌ 搜索失败: {response.status_code}")
            return []

    def filter_ripe_issues(self, min_stars=100, min_forks=10, max_comments=10):
        """
        过滤出合适的Issues（容易解决且有价值）

        Args:
            min_stars: 最小star数
            min_forks: 最小fork数
            max_comments: 最大评论数（太多评论可能竞争激烈）

        Returns:
            过滤后的Issues
        """
        ripe = []

        for issue in self.issues_found:
            repo = issue.get("repository", {})

            # 检查仓库星级
            stars = repo.get("stargazers_count", 0)
            if stars < min_stars:
                continue

            # 检查fork数
            forks = repo.get("forks_count", 0)
            if forks < min_forks:
                continue

            # 检查评论数（竞争程度）
            comments = issue.get("comments", 0)
            if comments > max_comments:
                continue

            # 检查是否是活跃项目
            repo_url = repo.get("url", "")
            repo_response = requests.get(repo_url, headers=self.headers)
            if repo_response.status_code == 200:
                repo_data = repo_response.json()
                pushed_at = repo_data.get("pushed_at", "")

                # 检查最后活跃时间（30天内有更新）
                repo_date = datetime.strptime(pushed_at.replace("+00:00", "").replace("Z", ""), "%Y-%m-%dT%H:%M:%S")
                days_since_update = (datetime.utcnow() - repo_date.replace(tzinfo=None)).days

                if days_since_update > 30:
                    continue

            ripe.append(issue)

        return ripe

    def analyze_issue(self, issue):
        """
        分析Issue，提取关键信息

        Args:
            issue: Issue对象

        Returns:
            分析结果字典
        """
        repo = issue.get("repository", {})

        return {
            "issue_number": issue.get("number"),
            "title": issue.get("title"),
            "url": issue.get("html_url"),
            "labels": [label.get("name") for label in issue.get("labels", [])],
            "comments": issue.get("comments"),
            "created_at": issue.get("created_at"),
            "updated_at": issue.get("updated_at"),

            "repo": {
                "name": repo.get("full_name"),
                "url": repo.get("html_url"),
                "stars": repo.get("stargazers_count"),
                "forks": repo.get("forks_count"),
                "language": repo.get("language"),
                "owner": repo.get("owner", {}).get("login")
            }
        }

    def generate_pr_template(self, issue_analysis, solution_description=""):
        """
        生成PR模板

        Args:
            issue_analysis: Issue分析结果
            solution_description: 解决方案描述

        Returns:
            PR信息
        """
        return {
            "title": f"Fix: {issue_analysis['title']}",
            "body": f"""
## 提交这个PR是为了修复 #{issue_analysis['issue_number']}

### 问题
{issue_analysis['title']}

### 解决方案
{solution_description}

### 测试
- [ ] 单元测试通过
- [ ] 代码格式化完成
- [ ] 文档已更新

### 截图
（如果需要，添加截图）

### 备注
我是 Bruce Zhang，专业Python自动化开发者。
GitHub: gladsavage

欢迎反馈和建议！
""",
            "base_branch": "master"
        }

    def suggest_actions(self, issues, top_n=10):
        """
        建议可执行的行动

        Args:
            issues: Issues列表
            top_n: 推荐前N个

        Returns:
            建议列表
        """
        suggestions = []

        for issue in issues[:top_n]:
            analysis = self.analyze_issue(issue)
            repo = analysis["repo"]

            suggestion = {
                "priority": "⭐⭐⭐⭐⭐" if repo["stars"] > 1000 else "⭐⭐⭐" if repo["stars"] > 300 else "⭐⭐",
                "repository": repo["name"],
                "stars": repo["stars"],
                "issue_title": analysis["title"],
                "issue_url": analysis["url"],
                "labels": ", ".join(analysis["labels"]),
                "difficulty": "简单" if "good first issue" in analysis["labels"] else "中等" if "help wanted" in analysis["labels"] else "困难",
                "competition": f"{analysis['comments']} 评论",
                "action": f"访问仓库，clone代码，查看Issue描述，创建分支解决问题，提交PR"
            }

            suggestions.append(suggestion)

        return suggestions

    def create_contribution_report(self, suggestions):
        """
        创建贡献报告

        Args:
            suggestions: 建议列表

        Returns:
            报告文本
        """
        report_lines = [
            "# 🎯 GitHub Issue Hunter - 贡献机会报告",
            f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            f"发现 {len(suggestions)} 个高价值贡献机会",
            "",
            "## 📋 推荐贡献项目（按优先级排序）",
            "",
        ]

        for i, suggestion in enumerate(suggestions, 1):
            report_lines.extend([
                f"### {i}. {suggestion['issue_title']}",
                "",
                f"**仓库**: ⭐ {suggestion['stars']} Stars | {suggestion['repository']}",
                f"**难度**: {suggestion['difficulty']}",
                f"**竞争程度**: {suggestion['competition']}",
                f"**标签**: {suggestion['labels']}",
                f"**优先级**: {suggestion['priority']}",
                "",
                f"🔗 **Issue链接**: {suggestion['issue_url']}",
                f"📂 **仓库链接**: https://github.com/{suggestion['repository']}",
                "",
                "**执行步骤**:",
                "```bash",
                "git clone https://github.com/" + suggestion['repository'] + ".git",
                "cd " + suggestion['repository'].split('/')[1],
                "git checkout -b fix-issue-" + str(suggestion.get('issue_number', 'XXX')),
                "# 修改代码...",
                "git add .",
                'git commit -m "Fix: ' + suggestion['issue_title'] + '"',
                "git push --set-upstream origin fix-issue-" + str(suggestion.get('issue_number', 'XXX')),
                "# 然后在GitHub上创建PR",
                "```",
                "",
                "---",
                ""
            ])

        report_lines.extend([
            "## 📊 统计信息",
            "",
            f"- 发现Issues: {len(suggestions)}个",
            f"- 高星级项目（1k+）: {len([s for s in suggestions if s['stars'] > 1000])}个",
            f"- 高竞争问题（>10评论）: {len([s for s in suggestions if int(s['competition'].split()[0]) > 10])}个",
            f"- 简单任务（good first issue）: {len([s for s in suggestions if 'good first issue' in s['labels']])}个",
            "",
            "## 💡 执行建议",
            "",
            "1. **今天就动手** - 选择2-3个简单的Issue，开始fork和修改",
            "2. **质量优先** - 仔细阅读Issue，确保解决正确的问题",
            "3. **积极参与** - 在Issue中提问，了解更多上下文",
            "4. **持续跟进** - PR提交后，积极回应维护者反馈",
            "5. **建立关系** - 与项目维护者互动，为未来合作铺路",
            "",
            "## 🎓 学习目标",
            "",
            "每次贡献都是学习机会：",
            "- 学习项目的代码风格和架构",
            "- 了解Python生态的最佳实践",
            "- 建立技术人脉",
            "- 提升代码评审和沟通能力",
            "",
            "---",
            "",
            "记录者: Bruce Zhang | GitHub: [gladsavage](https://github.com/gladsavage)",
        ])

        return "\n".join(report_lines)


# 使用示例
if __name__ == "__main__":
    print("🎯 GitHub Issue Hunter 启动...\n")

    hunter = IssueHunter()

    # 搜索合适的Issues
    print("🔍 搜索Python项目Issues...")
    issues = hunter.search_issues(
        query="label:'good first issue' language:python stars:>100 is:issue is:open",
        per_page=30
    )

    print(f"✅ 找到 {len(issues)} 个Issue\n")

    # 过滤出合适的
    print("🔧 过滤高价值Issues...")
    ripe_issues = hunter.filter_ripe_issues(
        min_stars=100,
        min_forks=10,
        max_comments=15
    )

    print(f"✅ 筛选出 {len(ripe_issues)} 个推荐Issues\n")

    # 生成建议
    suggestions = hunter.suggest_actions(ripe_issues, top_n=10)

    # 输出建议
    print("📋 推荐贡献机会（前5个）：")
    print("=" * 80)
    for i, suggestion in enumerate(suggestions[:5], 1):
        print(f"\n{i}. {suggestion['issue_title']}")
        print(f"   ⭐ {suggestion['stars']} Stars | {suggestion['repository']}")
        print(f"   难度: {suggestion['difficulty']} | 竞争: {suggestion['competition']}")
        print(f"   优先级: {suggestion['priority']}")
        print(f"   🔗 {suggestion['issue_url']}")

    # 生成报告
    report = hunter.create_contribution_report(suggestions)

    # 保存报告
    report_path = "issue_hunter_report.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)

    print(f"\n\n✅ 完整报告已生成: {report_path}")
    print(f"📊 共 {len(suggestions)} 个贡献机会，开始行动吧！")