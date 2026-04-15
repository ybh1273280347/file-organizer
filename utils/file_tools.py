import hashlib
import shutil
from pathlib import Path


def file_find(dir, extensions=None, recursive=False):
    """
    查找目录下的文件
    """
    dir = Path(dir)
    if not dir.exists():
        return iter(())

    glob_func = dir.rglob if recursive else dir.glob

    if extensions:
        exts = set(extensions)
        return (f for f in glob_func("*") if f.is_file() and f.suffix in exts)

    return (f for f in glob_func("*") if f.is_file())


def get_file_metadata(file_path, human_readable=True):
    """
    获取文件元数据
    """
    p = Path(file_path)

    assert p.is_file()
    s = p.stat().st_size
    delta_t = p.stat().st_mtime
    return s, delta_t


def file_move(src, dst):
    """
    移动文件/目录。
    """
    if src == dst:
        return

    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(src, dst)
    return dst


def file_delete(obj):
    """
    删除文件/目录。
    """
    paths = [Path(f) for f in obj] if isinstance(obj, (list, tuple)) else [Path(obj)]
    for p in paths:
        if p.is_file():
            p.unlink(missing_ok=True)
        elif p.is_dir():
            shutil.rmtree(p)


def compute_md5(file_path, chunk_size=8192):
    md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(chunk_size), b""):
            md5.update(chunk)
    return md5.hexdigest()
