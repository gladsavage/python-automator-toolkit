"""
📁 示例2：智能文件整理器
自动分类、重命名、去重文件

场景：
- 整理下载文件夹
- 相册自动分类
- 文档归档管理
"""

from file_processor import SmartFileProcessor
import os

# 设置目标文件夹
folder_path = './my_files'  # 替换为你的文件夹路径

# 创建处理器
processor = SmartFileProcessor(folder_path)

print("📁 开始整理文件...")

# 1. 按类型自动分类
print("\n🔧 按文件类型分类...")
stats = processor.organize_by_type()
print(f"✅ 分类完成！")
for folder, count in stats.items():
    print(f"   {folder}: {count} 个文件")

# 2. 批量重命名文件
print("\n🔧 批量重命名...")
count = processor.batch_rename('photo_')  # 给图片添加 'photo_' 前缀
print(f"✅ 重命名了 {count} 个文件")

# 3. 查找并删除重复文件
print("\n🔧 查找重复文件...")
duplicates = processor.find_duplicates()
if duplicates:
    print(f"发现 {len(duplicates)} 组重复文件，正在删除...")
    deleted = processor.deduplicate(delete=True)
    print(f"✅ 已删除 {deleted} 个重复文件，释放空间")
else:
    print("✅ 未发现重复文件")

# 4. 生成整理报告
print("\n📊 生成整理报告...")
report = processor.generate_report('organize_report.txt')
print(f"✅ 报告已生成: {report}")

# 5. 显示整理后的文件结构
print("\n📂 整理后的文件夹结构:")
print_tree(folder_path, max_depth=2)


def print_tree(path, prefix="", max_depth=None, current_depth=0):
    """
    打印文件夹树形结构
    """
    if max_depth is not None and current_depth >= max_depth:
        return

    try:
        items = sorted(os.listdir(path))
    except:
        return

    for i, item in enumerate(items):
        item_path = os.path.join(path, item)
        is_last = i == len(items) - 1
        current_prefix = "└── " if is_last else "├── "
        print(f"{prefix}{current_prefix}{item}")

        if os.path.isdir(item_path):
            next_prefix = prefix + ("    " if is_last else "│   ")
            print_tree(item_path, next_prefix, max_depth, current_depth + 1)


print("\n🎉 文件整理完成！")
print("💡 提示：运行 'watch_folder.py' 可实时监控文件夹变化，自动整理新文件")