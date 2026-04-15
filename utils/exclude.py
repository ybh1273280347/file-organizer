import fnmatch
from pathlib import Path

# ================== 系统关键目录（绝不触碰）==================
EXCLUDE_DIRS = {
    "$Recycle.Bin", "$RECYCLE.BIN",
    "System Volume Information",
    "Windows", "WinSxS", "System32", "SysWOW64", "Drivers", "DriverStore",
    "Program Files", "Program Files (x86)", "ProgramData",
    "Recovery", "Config.Msi", "MSOCache",
}

# ================== 环境敏感路径（支持通配符 * 和 ?）==================
ENVIRONMENT_PATTERNS = [
    # === Python 环境（通配符覆盖所有版本）===
    "Python", "Python[0-9]*", "pythoncore", "pypy*",
    ".venv", "venv", "virtualenv", "env",
    "conda", "miniconda*", "anaconda*",
    "pkgs", "envs", "conda-bld", "conda-meta",
    "site-packages", "pip",

    # === C++ 开发环境 ===
    "Visual Studio*", "VS", "VC", "Microsoft Visual Studio*",
    "Windows Kits", "MSBuild", "MSVC", "LLVM", "Clang", "GCC", "G++",
    "mingw*", "cygwin", "msys*",
    "CMake", "Ninja", "vcpkg", "conan",

    # === Java 环境 ===
    "Java", "jdk*", "jre*", "openjdk*", "graalvm*",
    ".m2", "Maven", "gradle*", ".gradle", "ivy",

    # === TypeScript / JavaScript 环境 ===
    "node_modules", "npm", "yarn", "pnpm",
    ".npm", ".yarn", ".pnpm-store",
    "npm-cache", "_cacache",
    "tsconfig.json", ".tsbuildinfo", ".swc",

    # === IDE 与 JetBrains 全家桶 ===
    "PyCharm*", "PycharmProjects",
    "Cursor", "Trae*", "VSCode", "Visual Studio Code",
    "JetBrains", "IntelliJ*", "CLion", "WebStorm", "GoLand",
    "Rider", "PhpStorm", "DataGrip", "RubyMine", "AppCode",
    ".idea", ".run", ".gradle", ".mvn",

    # === 包管理器与工具链 ===
    "cargo", "rustup", ".cargo", ".rustup",
    "go", "GOPATH", "GOROOT", "GOMODCACHE",
    "brew", "Homebrew", "MacPorts", "choco", "winget",

    # === 容器与虚拟化 ===
    "Docker*", "wsl*", "WSL*",
    "VMware*", "VirtualBox*", "Parallels*",

    # === 版本控制系统 ===
    ".git", ".svn", ".hg",

    # === 系统应用数据 ===
    "AppData", "Application Data", "Local Settings",

    # === 常见应用（防止误伤） ===
    "WPS Office", "Microsoft Office", "Adobe*", "Google*", "Mozilla*",
    "Steam*", "Epic Games*",
]


# ================== 具体受保护文件 ==================
PROTECTED_FILES = {
    ".env*",                     # 通配符覆盖所有 .env 变体
    "requirements*.txt",         # requirements.txt, requirements-dev.txt 等
    "README*",                   # README.md, README.rst, readme.txt 等
    "setup.py", "setup.cfg", "pyproject.toml",
    "package.json", "package-lock.json", "yarn.lock", "pnpm-lock.yaml",
    ".gitignore", ".gitattributes", ".gitmodules",
    "LICENSE*",                  # LICENSE, LICENSE.txt, LICENSE.md 等
    "Dockerfile*", ".dockerignore",
    "Makefile*", "CMakeLists.txt",
}


def matches_any_pattern(name: str, patterns) -> bool:
    """检查名称是否匹配任意通配符模式"""
    for pattern in patterns:
        if fnmatch.fnmatch(name, pattern):
            return True
    return False


def is_protected_file(file_path: Path) -> bool:
    """检查是否为受保护的文件（支持通配符）"""
    return matches_any_pattern(file_path.name, PROTECTED_FILES)


def should_skip(path: Path) -> bool:
    """检查路径是否位于系统关键目录"""
    parts = path.parts
    for excluded in EXCLUDE_DIRS:
        if excluded in parts:
            return True
    return False


def is_environment_path(path: Path) -> bool:
    """检查路径是否位于环境敏感目录（支持通配符）"""
    parts = path.parts
    for part in parts:
        if matches_any_pattern(part, ENVIRONMENT_PATTERNS):
            return True
    return False


def filter_files(files: list[Path]) -> list[Path]:
    """过滤掉所有受保护的文件和目录"""
    return [
        f for f in files
        if not should_skip(f)
        and not is_environment_path(f)
        and not is_protected_file(f)
    ]