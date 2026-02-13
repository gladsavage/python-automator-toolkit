#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Python Automator Toolkit 安装脚本
"""

from setuptools import setup, find_packages

with open('README.md', 'r', encoding='utf-8') as f:
    long_description = f.read()

setup(
    name='python-automator-toolkit',
    version='1.0.0',
    author='Bruce Zhang',
    author_email='58618441@qq.com',
    description='Python自动化工具集 - 爬虫、文件处理、价格监控、API集成',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/gladsavage/python-portfolio',
    packages=find_packages(),
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'Topic :: Software Development :: Libraries :: Python Modules',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
    ],
    python_requires='>=3.7',
    install_requires=[
        'requests>=2.25.0',
        'beautifulsoup4>=4.9.0',
        'pandas>=1.3.0',
        'lxml>=4.6.0',
    ],
    extras_require={
        'dev': [
            'pytest>=6.0',
            'black>=21.0',
        ],
    },
    entry_points={
        'console_scripts': [
            'web-scraper=universal_scraper:main',
            'file-processor=file_processor:main',
            'price-monitor=price_monitor:main',
            'api-connector=api_connector:main',
        ],
    },
)