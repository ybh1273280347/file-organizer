import mimetypes
from pathlib import Path

from .config import Rules, load_rules


class FileClassifier:
    def __init__(self, rules: Rules):
        self.rules = rules

    def classify(self, file_path: Path) -> tuple[str, str]:
        if file_path.name.startswith("~$"):
            return "temp", "Office临时文件"

        mime_type = mimetypes.guess_type(str(file_path))[0]
        extension = Path(file_path).suffix.lower()

        for category, rule in self.rules.categories.items():
            # 先匹配mime_type
            if mime_type is not None and mime_type in rule.mime_types:
                folder_name = rule.name
                return category, folder_name

            # 降级匹配拓展名
            if extension in rule.extensions:
                folder_name = rule.name
                return category, folder_name

        return "others", "其他"


# 全局单例
classifier = FileClassifier(load_rules())
