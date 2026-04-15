# config.py
from pathlib import Path

import yaml
from pydantic import BaseModel, Field


class CategoryRule(BaseModel):
    name: str
    mime_types: list[str] = Field(default_factory=list)
    extensions: list[str] = Field(default_factory=list)
    auto_delete: bool = False


class Rules(BaseModel):
    categories: dict[str, CategoryRule]


def load_rules(yaml_file: str = r"D:\MyProjects\FileOrganizer\rules.yaml") -> Rules:
    rules_path = Path(yaml_file)
    if not rules_path.exists():
        raise FileNotFoundError(f"File {yaml_file} not found")

    with open(rules_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    return Rules(**data)
