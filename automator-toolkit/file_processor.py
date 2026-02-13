#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Smart File Processor - 智能文件批量处理器
自动分类、重命名、转换文件

Author: Bruce Zhang
License: MIT
"""

import os
import shutil
import hashlib
from pathlib import Path
from typing import Dict, List, Tuple
from datetime import datetime
import json
import csv
import pandas as pd
from mimetypes import guess_type


class SmartFileProcessor:
    """智能文件处理器"""

    # 文件分类规则
    CATEGORIES = {
        'images': ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp', '.svg', '.ico'],
        'documents': ['.pdf', '.doc', '.docx', '.txt', '.md', '.rtf', '.odt', '.pages'],
        'data': ['.csv', '.xlsx', '.xls', '.json', '.xml', '.sql', '.db', '.parquet'],
        'code': ['.py', '.js', '.html', '.css', '.java', '.cpp', '.c', '.php', '.rb', '.go'],
        'video': ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm'],
        'audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.m4a'],
        'archive': ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2'],
        'presentations': ['.ppt', '.pptx', '.key'],
        'spreadsheets': ['.xlsx', '.xls', '.csv', '.ods']
    }

    def __init__(self, base_dir: str = './'):
        """初始化文件处理器"""
        self.base_dir = Path(base_dir)
        self.stats = {'processed': 0, 'moved': 0, 'renamed': 0, 'converted': 0}

    def organize_by_type(self, create_categories: bool = True) -> Dict[str, int]:
        """
        按文件类型自动分类整理

        Args:
            create_categories: 是否创建分类文件夹

        Returns:
            各分类的文件数量
        """
        results = {cat: 0 for cat in self.CATEGORIES.keys()}
        results['other'] = 0

        if not self.base_dir.exists():
            print(f"❌ 目录不存在: {self.base_dir}")
            return results

        for filepath in self.base_dir.rglob('*'):
            if filepath.is_file():
                # 获取扩展名
                ext = filepath.suffix.lower()

                # 查找分类
                category = 'other'
                for cat, extensions in self.CATEGORIES.items():
                    if ext in extensions:
                        category = cat
                        break

                # 创建分类文件夹
                if create_categories:
                    category_dir = self.base_dir / category
                    category_dir.mkdir(exist_ok=True)

                # 移动文件
                target_dir = category_dir if create_categories else self.base_dir
                target_path = target_dir / filepath.name

                # 避免重复命名
                counter = 1
                while target_path.exists():
                    name = filepath.stem
                    ext = filepath.suffix
                    target_path = target_dir / f"{name}_{counter}{ext}"
                    counter += 1

                # 移动文件
                if str(target_path) != str(filepath):
                    shutil.move(str(filepath), str(target_path))
                    print(f"✅ 移动: {filepath.name} → {category}/")
                    self.stats['moved'] += 1

                results[category] += 1
                self.stats['processed'] += 1

        return results

    def batch_rename(self, pattern: str = "file", preserve_ext: bool = True) -> int:
        """
        批量重命名文件

        Args:
            pattern: 命名模式
            preserve_ext: 是否保留扩展名

        Returns:
            重命名的文件数量
        """
        renamed = 0

        for filepath in sorted(self.base_dir.rglob('*')):
            if filepath.is_file():
                new_name = f"{pattern}{renamed + 1}"
                if preserve_ext:
                    new_name += filepath.suffix

                new_path = self.base_dir / new_name

                if not new_path.exists():
                    # 只重命名当前目录下的文件
                    if filepath.parent == self.base_dir:
                        filepath.rename(new_path)
                        print(f"✅ 重命名: {filepath.name} → {new_name}")
                        renamed += 1
                        self.stats['renamed'] += 1

        return renamed

    def batch_rename_by_pattern(self, old_pattern: str, new_pattern: str, dry_run: bool = False) -> int:
        """
        按模式批量重命名

        Args:
            old_pattern: 要替换的模式
            new_pattern: 新模式
            dry_run: 是否只是预览（不实际重命名）

        Returns:
            重命名的文件数量
        """
        renamed = 0

        for filepath in sorted(self.base_dir.rglob('*')):
            if filepath.is_file():
                if old_pattern in filepath.name:
                    old_name = filepath.name
                    new_name = filepath.name.replace(old_pattern, new_pattern)

                    new_path = filepath.parent / new_name

                    if dry_run:
                        print(f"[预览] {old_name} → {new_name}")
                    else:
                        if not new_path.exists():
                            filepath.rename(new_path)
                            print(f"✅ 重命名: {old_name} → {new_name}")
                            renamed += 1
                            self.stats['renamed'] += 1

        return renamed

    def deduplicate(self, delete: bool = False) -> List[Tuple[str, str]]:
        """
        查找重复文件（通过MD5哈希）

        Args:
            delete: 是否删除重复文件

        Returns:
            重复文件列表 [(原文件, 重复文件), ...]
        """
        file_hashes = {}
        duplicates = []

        for filepath in self.base_dir.rglob('*'):
            if filepath.is_file():
                # 计算文件哈希
                try:
                    file_hash = self._calculate_hash(filepath)

                    if file_hash in file_hashes:
                        # 发现重复
                        original = file_hashes[file_hash]
                        duplicate = str(filepath)
                        duplicates.append((original, duplicate))
                        print(f"⚠️ 发现重复: {original} ↔ {duplicate}")

                        if delete:
                            filepath.unlink()
                            print(f"  🗑️ 已删除: {filepath.name}")
                    else:
                        file_hashes[file_hash] = str(filepath)

                except Exception as e:
                    print(f"❌ 处理文件错误 {filepath}: {e}")

        return duplicates

    def _calculate_hash(self, filepath: Path, chunk_size: int = 8192) -> str:
        """计算文件MD5哈希"""
        md5 = hashlib.md5()
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(chunk_size), b''):
                md5.update(chunk)
        return md5.hexdigest()

    def convert_format(self, source_format: str, target_format: str) -> int:
        """
        批量转换文件格式

        Args:
            source_format: 源格式（如'csv'）
            target_format: 目标格式（如'json'）

        Returns:
            转换的文件数量
        """
        converted = 0
        source_ext = f'.{source_format.lstrip(".")}'

        for filepath in self.base_dir.rglob(f'*{source_ext}'):
            if filepath.is_file():
                try:
                    # 根据源格式和目标格式选择转换方式
                    target_path = filepath.with_suffix(f'.{target_format.lstrip(".")}')

                    # CSV → JSON
                    if source_format in ['csv'] and target_format == 'json':
                        df = pd.read_csv(filepath)
                        df.to_json(target_path, orient='records', force_ascii=False, indent=2)

                    # CSV → Excel
                    elif source_format in ['csv'] and target_format in ['xlsx', 'xls']:
                        df = pd.read_csv(filepath)
                        df.to_excel(target_path, index=False)

                    # JSON → CSV
                    elif source_format in ['json'] and target_format == 'csv':
                        with open(filepath, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                        df = pd.DataFrame(data)
                        df.to_csv(target_path, index=False)

                    # Excel → CSV
                    elif source_format in ['xlsx', 'xls'] and target_format == 'csv':
                        df = pd.read_excel(filepath)
                        df.to_csv(target_path, index=False)

                    print(f"✅ 转换: {filepath.name} → {target_path.name}")
                    converted += 1
                    self.stats['converted'] += 1

                except Exception as e:
                    print(f"❌ 转换失败 {filepath}: {e}")

        return converted

    def organize_by_date(self, date_format: str = 'YYYY-MM') -> int:
        """
        按日期整理文件

        Args:
            date_format: 日期格式 (YYYY-MM, YYYY, YYYY-MM-DD)

        Returns:
            移动的文件数量
        """
        organized = 0

        for filepath in self.base_dir.rglob('*'):
            if filepath.is_file():
                # 获取文件修改时间
                mtime = datetime.fromtimestamp(filepath.stat().st_mtime)

                # 根据格式确定文件夹名
                if date_format == 'YYYY-MM':
                    folder_name = mtime.strftime('%Y-%m')
                elif date_format == 'YYYY':
                    folder_name = mtime.strftime('%Y')
                elif date_format == 'YYYY-MM-DD':
                    folder_name = mtime.strftime('%Y-%m-%d')
                else:
                    folder_name = mtime.strftime('%Y-%m')

                # 创建文件夹
                target_dir = self.base_dir / folder_name
                target_dir.mkdir(exist_ok=True)

                # 移动文件
                target_path = target_dir / filepath.name
                if not target_path.exists() and filepath.parent == self.base_dir:
                    shutil.move(str(filepath), str(target_path))
                    print(f"✅ 移动: {filepath.name} → {folder_name}/")
                    organized += 1
                    self.stats['moved'] += 1

        return organized

    def get_stats(self) -> Dict:
        """获取处理统计信息"""
        return self.stats

    def reset_stats(self):
        """重置统计信息"""
        self.stats = {'processed': 0, 'moved': 0, 'renamed': 0, 'converted': 0}


def demo_organize():
    """演示：文件分类"""
    processor = SmartFileProcessor('./demo_files')
    stats = processor.organize_by_type()
    print("\n分类结果:")
    for category, count in stats.items():
        if count > 0:
            print(f"  {category}: {count} 个文件")
    print(f"\n总计: {processor.stats['processed']} 个文件, {processor.stats['moved']} 个移动")


def demo_rename():
    """演示：批量重命名"""
    processor = SmartFileProcessor('./demo_files')
    renamed = processor.batch_rename("photo_")
    print(f"✅ 重命名了 {renamed} 个文件")


def demo_deduplicate():
    """演示：查找重复文件"""
    processor = SmartFileProcessor('./demo_files')
    duplicates = processor.deduplicate(delete=False)
    print(f"\n发现 {len(duplicates)} 对重复文件")


if __name__ == "__main__":
    print("""
╔════════════════════════════════════════════════════╗
║      Smart File Processor - 智能文件批量处理器      ║
║                   Bruce Zhang                     ║
╚════════════════════════════════════════════════════╝

使用方法:

# 1. 按文件类型分类
processor = SmartFileProcessor('./path/to/files')
stats = processor.organize_by_type()

# 2. 批量重命名
processor.batch_rename('photo_')

# 3. 模式替换
processor.batch_rename_by_pattern('old', 'new')

# 4. 删除重复文件
processor.deduplicate(delete=True)

# 5. 转换格式
processor.convert_format('csv', 'json')

# 6. 按日期整理
processor.organize_by_date('YYYY-MM')

详细文档和示例！
    """)