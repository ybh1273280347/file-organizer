from pathlib import Path

from organize.classifier import classifier
from organize.cleaner import cleaner
from utils.async_tools import run_in_threads
from utils.file_tools import file_delete, file_find, file_move


class Organizer:
    def __init__(self, max_workers: int = 4, limit: int = 5):
        self.max_workers = max_workers
        self.limit = limit

    def _generate_plans(
        self, folder: Path, files: list[Path]
    ) -> list[tuple[str, str | None]]:
        plans = []
        for file_path in files:
            category, dst_folder_name = classifier.classify(file_path)
            dst_folder = folder / dst_folder_name
            dst_folder.mkdir(parents=True, exist_ok=True)

            rule = classifier.rules.categories.get(category)
            if rule and rule.auto_delete:
                plans.append((str(file_path), None))
                continue

            # 处理同名冲突
            dst_path = dst_folder / file_path.name
            if dst_path.exists():
                base = dst_path.stem
                ext = dst_path.suffix
                count = 1
                while dst_path.exists():
                    dst_path = dst_folder / f"{base}_{count}{ext}"
                    count += 1

            plans.append((str(file_path), str(dst_path)))
        return plans

    def _get_count_and_args(self, folder: Path, files: list[Path]):
        plans = self._generate_plans(folder, files)
        move_args, delete_args = [], []
        move_count = delete_count = 0

        print(f"\n📂 共发现 {len(files)} 个文件：\n")

        for src, dst in plans:
            src_name = Path(src).name
            if dst:
                move_count += 1
                move_args.append((src, dst))
                dst_folder_name = Path(dst).parent.name
                print(f"   🔹 {src_name} → {dst_folder_name}")
            else:
                delete_count += 1
                delete_args.append((src,))
                print(f"   🔸 {src_name} → 🗑️ 删除")

        print(f"\n📊 共移动 {move_count} 个文件，删除 {delete_count} 个文件")
        return move_count, move_args, delete_count, delete_args

    async def execute(self, folder: str, recursive: bool = False):
        folder = Path(folder).resolve()
        if not folder.exists():
            print(f"❌ 目录不存在: {folder}")
            return

        files = list(file_find(folder, recursive=recursive))
        if not files:
            print("📭 文件夹为空")
            return

        move_count, move_args, delete_count, delete_args = self._get_count_and_args(
            folder, files
        )

        choice = input("\n是否执行？(y/N): ").strip()
        if choice == "y":
            if delete_args:
                print(f"\n🗑️ 正在删除 {len(delete_args)} 个垃圾文件...")
                await run_in_threads(
                    file_delete,
                    args_list=delete_args,
                    max_workers=self.max_workers,
                    limit=self.limit,
                )
            if move_args:
                print(f"\n🚀 开始移动 {len(move_args)} 个文件...")
                await run_in_threads(
                    file_move,
                    args_list=move_args,
                    max_workers=self.max_workers,
                    limit=self.limit,
                )
            cleaner.clean_empty_folders(folder)
            print("✅ 全部操作完成！")

        else:
            print("❌ 操作已取消。")


organizer = Organizer()
