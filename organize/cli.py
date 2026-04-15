#!/usr/bin/env python3
"""
文件整理工具 CLI

用法:
  file-organizer organize <folder> [--recursive]
  file-organizer clean-empty <folder>
  file-organizer clean-old <folder> [--days <days>] [--recursive]
  file-organizer clean-duplicates <folder> [--recursive]
  file-organizer clean-large <folder> [--threshold <MB>] [--recursive]
  file-organizer --help
  file-organizer --version
"""

import asyncio
import argparse
import sys
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from organize.organizer import organizer
from organize.cleaner import cleaner


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        prog='file-organizer',
        description='文件整理工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 整理文件夹
  file-organizer organize ~/Downloads
  
  # 递归整理文件夹
  file-organizer organize ~/Downloads --recursive
  
  # 清理空文件夹（默认递归）
  file-organizer clean-empty ~/Downloads
  
  # 清理30天前的旧文件
  file-organizer clean-old ~/Downloads
  
  # 清理7天前的旧文件（递归）
  file-organizer clean-old ~/Downloads --days 7 --recursive
  
  # 清理重复文件
  file-organizer clean-duplicates ~/Downloads
  
  # 递归清理重复文件
   file-organizer clean-duplicates ~/Downloads --recursive
  
  # 清理当前目录的临时文件
  file-organizer clean-temp ~/Downloads
    
  # 递归清理临时文件
  file-organizer clean-temp ~/Downloads --recursive
  
# 清理大于100MB的大文件
  file-organizer clean-large ~/Downloads
  
  # 递归清理大于500MB的大文件
  file-organizer clean-large ~/Downloads --threshold 500 --recursive
  
  """)
    
    parser.add_argument('--version', action='version', version='file-organizer 1.0.0')
    
    subparsers = parser.add_subparsers(dest='command', required=True, help='命令')
    
    # organize 命令
    organize_parser = subparsers.add_parser('organize', help='整理文件')
    organize_parser.add_argument('folder', help='要整理的文件夹')
    organize_parser.add_argument('--recursive', '-r', action='store_true', help='递归整理子文件夹')
    
    # clean-empty 命令
    clean_empty_parser = subparsers.add_parser('clean-empty', help='清理空文件夹')
    clean_empty_parser.add_argument('folder', help='要清理的文件夹')
    
    # clean-old 命令
    clean_old_parser = subparsers.add_parser('clean-old', help='清理旧文件')
    clean_old_parser.add_argument('folder', help='要清理的文件夹')
    clean_old_parser.add_argument('--days', type=int, default=30, help='天数阈值（默认30天）')
    clean_old_parser.add_argument('--recursive', '-r', action='store_true', help='递归清理子文件夹')
    
    # clean-duplicates 命令
    clean_duplicates_parser = subparsers.add_parser('clean-duplicates', help='清理重复文件')
    clean_duplicates_parser.add_argument('folder', help='要清理的文件夹')
    clean_duplicates_parser.add_argument('--recursive', '-r', action='store_true', help='递归清理子文件夹')

    # clean-temp 命令
    clean_temp_parser = subparsers.add_parser('clean-temp', help='清理临时文件（temp 分类）')
    clean_temp_parser.add_argument('folder', help='要清理的文件夹')
    clean_temp_parser.add_argument('--recursive', '-r', action='store_true', help='递归清理子文件夹')

    # clean-large 命令
    clean_large_parser = subparsers.add_parser('clean-large', help='清理大文件')
    clean_large_parser.add_argument('folder', help='要扫描的文件夹')
    clean_large_parser.add_argument('--threshold', type=int, default=100, help='大小阈值（MB），默认100MB')
    clean_large_parser.add_argument('--recursive', '-r', action='store_true', help='递归扫描子文件夹')

    return parser.parse_args()


async def main():
    """主函数"""
    args = parse_args()
    folder = Path(args.folder).resolve()
    
    if not folder.exists():
        print(f"❌ 目录不存在: {folder}")
        sys.exit(1)
    
    if not folder.is_dir():
        print(f"❌ {folder} 不是一个目录")
        sys.exit(1)
    
    if args.command == 'organize':
        print(f"📁 开始整理文件夹: {folder}")
        await organizer.execute(str(folder), args.recursive)
    
    elif args.command == 'clean-empty':
        print(f"🧹 开始清理空文件夹: {folder}")
        cleaner.clean_empty_folders(folder)
    
    elif args.command == 'clean-old':
        print(f"⏰ 开始清理超过 {args.days} 天的旧文件: {folder}")
        cleaner.clean_old_files(folder, args.days, args.recursive)
    
    elif args.command == 'clean-duplicates':
        print(f"🔍 开始清理重复文件: {folder}")
        cleaner.clean_duplicate_files(folder, args.recursive)

    elif args.command == 'clean-temp':
        print(f"🗑️ 开始清理临时文件: {folder}")
        cleaner.clean_temp_files(folder, args.recursive)

    elif args.command == 'clean-large':
        print(f"🐘 开始清理大文件（阈值: {args.threshold} MB）: {folder}")
        cleaner.clean_large_files(
            folder=folder,
            size_threshold_mb=args.threshold,
            recursive=args.recursive
        )


def cli_main():
    """同步入口，供 setuptools entry_points 调用"""
    asyncio.run(main())

if __name__ == '__main__':
    cli_main()
