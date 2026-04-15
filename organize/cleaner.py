# cleaner.py
import os
import time
from collections import defaultdict
from operator import itemgetter
from pathlib import Path
from typing import Callable, Optional

from organize.classifier import classifier
from utils.exclude import filter_files, EXCLUDE_DIRS, should_skip, is_environment_path
from utils.file_tools import compute_md5, file_delete, file_find, get_file_metadata


class FileCleaner:

    def _interactive_delete_files(
            self,
            files: list[Path],
            folder: Path,
            item_display: Optional[Callable[[Path], str]] = None,
    ) -> dict:
        """
        逐个展示文件，由用户决定删除、跳过或退出。

        Args:
            files: 待处理的文件路径列表
            folder: 根目录（用于显示相对路径）
            item_display: 可选回调，接受文件路径，返回自定义显示字符串（如文件大小）

        Returns:
            dict: {"deleted": 删除数量, "skipped": 跳过数量, "total_size_freed": 释放字节数}
        """
        stats = {"deleted": 0, "skipped": 0, "total_size_freed": 0}
        total_files = len(files)

        for idx, file_path in enumerate(files, 1):
            # 构建显示信息
            display_str = item_display(file_path) if item_display else file_path.relative_to(folder)
            print(f"[{idx} | {total_files}] {display_str}")

            while True:
                choice = input("      操作: (d)删除 / (s)跳过 / (q)退出 ? ").strip().lower()
                if choice == "q":
                    print(f"\n👋 已退出。")
                    print(f"本次会话: 删除 {stats['deleted']} 个, 跳过 {stats['skipped']} 个")
                    return stats
                elif choice == "s":
                    stats["skipped"] += 1
                    print("      ⏭️ 已跳过\n")
                    break
                elif choice == "d":
                    try:
                        size_bytes, _ = get_file_metadata(file_path, human_readable=False)
                        file_delete(str(file_path))
                        stats["deleted"] += 1
                        stats["total_size_freed"] += size_bytes
                        print("      ✅ 已删除\n")
                    except Exception as e:
                        print(f"      ❌ 删除失败: {e}\n")
                    break
                else:
                    print("      ⚠️ 无效输入，请输入 d / s / q")
        return stats

    def clean_empty_folders(self, folder: Path | str):
        deleted_count = 0
        for root, dirs, files in os.walk(folder, topdown=False):
            # 原地过滤：从 dirs 中移除敏感目录
            dirs[:] = [
                d for d in dirs
                if d not in EXCLUDE_DIRS
                   and not should_skip(Path(root) / d)
                   and not is_environment_path(Path(root) / d)
            ]
            for d in dirs:
                dir_path = Path(root) / d
                try:
                    dir_path.rmdir()
                    deleted_count += 1
                    print(f"   🧹 已清理空文件夹: {dir_path.relative_to(folder)}")
                except OSError:
                    pass
        print(f"✨ 共清理 {deleted_count} 个空文件夹")

    def clean_old_files(self, folder: Path | str, days: int = 30, recursive: bool = True):
        folder = Path(folder).resolve()
        if not folder.exists():
            print(f"❌ 目录不存在: {folder}")
            return

        now = time.time()
        threshold = now - (days * 24 * 60 * 60)
        to_delete = []

        files = list(file_find(folder, recursive=recursive))
        files = filter_files(files)
        for file_path in files:
            try:
                _, mtime = get_file_metadata(file_path)
                if mtime < threshold:
                    to_delete.append(file_path)
            except Exception as e:
                print(f"   ⚠️ 无法读取文件信息: {file_path} ({e})")

        if not to_delete:
            print(f"✨ 没有超过 {days} 天的旧文件")
            return

        # 计算总大小
        total_size = sum(get_file_metadata(f)[0] for f in to_delete)
        print(f"\n📂 发现 {len(to_delete)} 个超过 {days} 天的旧文件，共占用 {total_size / (1024 ** 3):.2f} GB")

        # 只展示前 20 个作为示例
        print("\n示例文件：")
        for f in to_delete[:20]:
            print(f"   🗑️ {f.relative_to(folder)}")
        if len(to_delete) > 20:
            print(f"   ... 还有 {len(to_delete) - 20} 个文件")

        choice = input("\n是否删除以上所有旧文件？(y/N): ").strip()
        if choice == "y":
            deleted = 0
            for f in to_delete:
                try:
                    file_delete(str(f))
                    deleted += 1
                except Exception:
                    pass
            print(f"\n✨ 共删除 {deleted} 个旧文件，释放 {total_size / (1024 ** 3):.2f} GB")
        else:
            print("❌ 操作已取消。")

    def find_duplicate_files(self, folder: Path | str, recursive: bool = True) -> dict[str, list[Path]]:
        size_map = defaultdict(list)
        hash_map = defaultdict(list)

        files = list(file_find(folder, recursive=recursive))  # 这里内部会安全转为 Path
        files = filter_files(files)
        for file_path in files:
            try:
                size, _ = get_file_metadata(file_path)
                size_map[size].append(file_path)
            except Exception as e:
                print(f"   ⚠️ 无法读取文件信息: {file_path} ({e})")

        for size, files_list in size_map.items():
            if len(files_list) < 2:
                continue
            for file_path in files_list:
                try:
                    file_hash = compute_md5(file_path)
                    hash_map[file_hash].append(file_path)
                except Exception as e:
                    print(f"   ⚠️ 无法读取文件信息: {file_path} ({e})")

        return {h: paths for h, paths in hash_map.items() if len(paths) > 1}

    def clean_duplicate_files(self, folder: Path | str, recursive: bool = True):
        folder = Path(folder).resolve()
        if not folder.exists():
            print(f"❌ 目录不存在: {folder}")
            return

        duplicates = self.find_duplicate_files(folder, recursive)
        if not duplicates:
            print("✨ 没有发现重复文件")
            return

        deleted_count = 0
        for file_hash, files in duplicates.items():
            # 按修改时间排序，最新的在最后
            to_delete = sorted(files, key=lambda f: get_file_metadata(f)[1])[:-1]
            for f in to_delete:
                try:
                    file_delete(str(f))
                    deleted_count += 1
                    print(f"   🗑️ 已删除: {f.relative_to(folder)}")
                except Exception as e:
                    print(f"   ⚠️ 删除失败 {f.relative_to(folder)}: {e}")
        print(f"\n✅ 共删除 {deleted_count} 个冗余文件")

    def clean_temp_files(self, folder: Path | str, recursive: bool = False):
        folder = Path(folder).resolve()
        if not folder.exists():
            print(f"❌ 目录不存在: {folder}")
            return

        files = list(file_find(folder, recursive=recursive))
        files = filter_files(files)
        if not files:
            print("📭 文件夹为空")
            return

        # 筛选出 temp 分类的文件
        temp_files = [f for f in files if classifier.classify(f)[0] == "temp"]
        if not temp_files:
            print("✨ 没有发现临时文件")
            return

        # 预览
        print(f"\n📂 发现 {len(temp_files)} 个临时文件：\n")
        for f in temp_files:
            print(f"   🗑️ 将删除: {f.relative_to(folder)}")

        # 确认
        choice = input("\n是否删除这些临时文件？(y/N): ").strip()
        if choice == 'y':
            deleted_count = 0
            for f in temp_files:
                try:
                    file_delete(str(f))
                    deleted_count += 1
                    print(f"   ✅ 已删除: {f.relative_to(folder)}")
                except Exception as e:
                    print(f"   ❌ 删除失败 {f.relative_to(folder)}: {e}")
            print(f"\n✨ 共删除 {deleted_count} 个临时文件")
            return
        else:
            print("❌ 操作已取消。")
            return

    def find_large_files(self, folder: Path | str, size_threshold_mb: int = 100, recursive: bool = True) -> list[
        tuple[Path, float]]:
        files = list(file_find(folder, recursive=recursive))
        files = filter_files(files)
        large_files = []

        for file_path in files:
            try:
                size_bytes, _ = get_file_metadata(file_path, human_readable=False)
                if size_bytes >= size_threshold_mb * 1024 * 1024:
                    large_files.append((file_path, size_bytes))
            except Exception:
                continue

        # 按文件大小从大到小排列
        return sorted(large_files, key=itemgetter(1), reverse=True)

    def clean_large_files(self, folder: Path | str, size_threshold_mb: int = 100, recursive: bool = True):
        folder = Path(folder).resolve()
        if not folder.exists():
            print(f"❌ 目录不存在: {folder}")
            return

        print(f"🔍 正在扫描大于 {size_threshold_mb}MB 的文件...")
        large_files = self.find_large_files(folder, size_threshold_mb, recursive)

        if not large_files:
            print(f"✨ 没有发现大于 {size_threshold_mb} MB 的文件")
            return

        total_size_bytes = sum(size for _, size in large_files)
        total_size_gb = total_size_bytes / (1024 ** 3)
        num_large_files = len(large_files)

        print(f"\n📊 发现 {num_large_files} 个大文件，共占用 {total_size_gb:.2f} GB")
        print("将逐个展示，请对每个文件做出判断：")

        def display_large_file(f: Path) -> str:
            size_bytes = next(size for path, size in large_files if path == f)
            size_mb = size_bytes / (1024 * 1024)
            size_gb = size_bytes / (1024 ** 3)
            size_str = f"{size_gb:.2f} GB" if size_gb >= 1 else f"{size_mb:.1f} MB"
            return f"📁 {size_str:>10}  {f.relative_to(folder)}"

        file_paths = [f for f, _ in large_files]
        stats = self._interactive_delete_files(
            files=file_paths,
            folder=folder,
            item_display=display_large_file,
        )

        freed_gb = stats['total_size_freed'] / (1024 ** 3)
        print(f"\n📊 清理完成:")
        print(f"   删除: {stats['deleted']} 个文件")
        print(f"   跳过: {stats['skipped']} 个文件")
        print(f"   释放空间: {freed_gb:.2f} GB")


cleaner = FileCleaner()
