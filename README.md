# 文件整理工具 (File Organizer)

一个强大且安全的文件整理与磁盘清理工具，帮助你自动分类、清理混乱的文件，释放磁盘空间。

## ✨ 功能特性

- **📁 智能文件分类**：根据 MIME 类型和扩展名自动归类，支持自定义规则。
- **🧹 清理空文件夹**：递归清理指定目录下的所有空目录。
- **⏰ 清理旧文件**：按最后修改时间删除超过指定天数的文件。
- **🔍 清理重复文件**：基于 MD5 哈希检测并清理重复文件，自动保留最新副本。
- **🗑️ 清理临时文件**：识别并删除常见的临时文件、缓存文件（如 `.tmp`、`~$*`）。
- **🐘 清理大文件**：扫描大文件，逐个确认删除，快速释放磁盘空间。
- **⚡ 异步并发处理**：移动和删除操作高效并发，处理大量文件依然流畅。
- **🛡️ 安全边界**：内置系统目录黑名单（如 `C:\Windows`、`$Recycle.Bin`），避免误操作。
- **👀 预览与确认**：所有删除操作均先预览、后确认，安全可控。

## 📦 安装

### 从源码安装（推荐）

```bash
git clone https://github.com/yourusername/file-organizer.git
cd file-organizer
pip install -e .
```

安装后，即可在终端全局使用 `file-organizer` 命令。

### 直接运行（无需安装）

如果你不想安装，也可以在项目根目录直接运行：

```bash
python main.py <命令> <参数>
```

## 🚀 使用方法

### 查看帮助

```bash
file-organizer --help
file-organizer --version
```

### 整理文件（自动分类）

```bash
# 整理当前文件夹（不递归子文件夹）
file-organizer organize ~/Downloads

# 递归整理所有子文件夹
file-organizer organize ~/Downloads --recursive
```

分类规则由 `rules.yaml` 定义，默认会生成带 Emoji 的友好文件夹名（如 `📸 照片`、`📄 文档`）。

### 清理空文件夹

```bash
file-organizer clean-empty ~/Documents
```

递归删除指定目录下的所有空目录，保持目录树整洁。

### 清理旧文件

```bash
# 删除 30 天前的旧文件
file-organizer clean-old ~/Downloads

# 删除 7 天前的旧文件，并递归子文件夹
file-organizer clean-old ~/Downloads --days 7 --recursive
```

工具会先列出待删除的文件，输入 `y` 确认后执行。

### 清理重复文件

```bash
# 清理当前目录的重复文件（保留最新的一份）
file-organizer clean-duplicates ~/Photos

# 递归扫描子文件夹
file-organizer clean-duplicates ~/Photos --recursive
```

### 清理临时文件

```bash
# 清理常见临时文件（.tmp、.crdownload、Office 锁文件等）
file-organizer clean-temp ~/Downloads

# 递归清理
file-organizer clean-temp ~/Downloads --recursive
```

注意：临时文件的定义可在 `rules.yaml` 的 `temp` 分类中配置，并可通过 `auto_delete: true` 标记为直接删除。

### 清理大文件（交互式逐个确认）

```bash
# 扫描大于 100 MB 的文件，逐个确认操作
file-organizer clean-large ~/Downloads

# 自定义阈值（如 500 MB），并递归扫描
file-organizer clean-large D:/Projects --threshold 500 --recursive
```

运行后会依次展示每个大文件的大小和路径，你可以选择 `(d)删除`、`(s)跳过` 或 `(q)退出`。

## ⚙️ 配置文件（`rules.yaml`）

工具通过 `rules.yaml` 定义文件分类规则。你可以自由修改以符合自己的整理习惯。

```yaml
categories:
  photos:
    name: "📸 照片"
    mime_types: ["image/jpeg", "image/png", "image/gif"]
    extensions: [".heic", ".raw"]
  documents:
    name: "📄 文档"
    mime_types: ["application/pdf", "text/plain"]
    extensions: [".md", ".txt"]
  temp:
    name: "临时文件"
    extensions: [".tmp", ".crdownload", ".log"]
    auto_delete: true   # 此类文件在 organize 时会被直接删除
```

- `name`：生成的文件夹名称。
- `mime_types`：基于 MIME 类型匹配（优先）。
- `extensions`：基于扩展名匹配（作为补充）。
- `auto_delete`：若为 `true`，执行 `organize` 命令时此类文件将被直接删除（而非移动）。

## 🛡️ 安全机制

- **预览确认**：所有删除类命令（`clean-old`、`clean-duplicates`、`clean-temp`、`clean-large`）均会先展示待操作文件列表，需要用户输入 `y` 确认后方可执行。
- **系统目录保护**：内置黑名单自动跳过 `C:\Windows`、`C:\Program Files`、`$Recycle.Bin` 等系统关键目录，防止误删系统文件。
- **大文件逐个确认**：`clean-large` 采用交互式逐个确认，确保你不会误删重要数据。
- **同名冲突处理**：`organize` 命令在目标位置存在同名文件时，会自动重命名（添加 `_1`、`_2` 后缀），不会覆盖原文件。

## 📋 命令速查表

| 命令 | 功能 | 常用选项 |
| :--- | :--- | :--- |
| `organize` | 按规则自动分类文件 | `--recursive` |
| `clean-empty` | 删除空文件夹 | 默认递归 |
| `clean-old` | 删除超过指定天数的旧文件 | `--days N`, `--recursive` |
| `clean-duplicates` | 删除重复文件（保留最新） | `--recursive` |
| `clean-temp` | 删除临时文件 | `--recursive` |
| `clean-large` | 交互式清理大文件 | `--threshold MB`, `--recursive` |

## 🔧 系统要求

- Python 3.9 及以上
- 依赖包：`pyyaml`、`pydantic`

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📁 项目结构

项目采用模块化设计，代码结构清晰，易于维护和扩展：

```
PythonProject5/
├── setup.py             # 包安装配置
├── config.py            # 配置加载与解析
├── rules.yaml           # 文件分类规则（可自定义）
├── README.md            # 项目说明文档
├── pyproject.toml       # 现代Python项目配置
├── .gitignore           # Git忽略文件配置
├── organize/            # 核心功能模块
│   ├── __init__.py
│   ├── cli.py           # CLI 入口
│   ├── classifier.py    # 文件分类引擎
│   ├── cleaner.py       # 各类清理功能实现
│   └── organizer.py     # 文件组织与移动逻辑
├── utils/               # 工具函数库
│   ├── __init__.py
│   ├── async_tools.py   # 异步并发工具
│   ├── exclude.py       # 系统目录排除规则
│   └── file_tools.py    # 底层文件操作工具
└── file_organizer.egg-info/  # 安装生成目录
```

### 模块职责说明

- **main.py**：命令行入口，使用 `argparse` 解析命令参数，调用对应功能模块。
- **organize/classifier.py**：文件分类核心，根据 `rules.yaml` 定义的规则对文件进行分类。
- **organize/cleaner.py**：实现各种清理功能，包括空文件夹、旧文件、重复文件、临时文件和大文件清理。
- **organize/organizer.py**：文件组织逻辑，处理文件移动、重命名和目录创建。
- **utils/async_tools.py**：提供异步并发处理能力，加速文件操作。
- **utils/exclude.py**：定义系统目录排除规则，保护系统关键目录。
- **utils/file_tools.py**：封装底层文件操作，如查找、移动、删除、计算哈希等。
- **rules.yaml**：可自定义的文件分类规则，支持按 MIME 类型和扩展名分类。

## 📄 许可证

MIT License

---

现在，打开终端，让混乱的文件夹重归秩序吧 ✨