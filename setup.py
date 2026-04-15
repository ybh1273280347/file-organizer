from setuptools import setup, find_packages

setup(
    name="file-organizer",
    version="1.0.0",
    description="智能文件整理与磁盘清理工具",
    author="Ybh",
    author_email="ybh1273280347@example.com",
    url="https://github.com/ybh1273280347/file-organizer",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        "pyyaml",
        "pydantic",
    ],
    entry_points={
        "console_scripts": [
            "file-organizer=organize.cli:cli_main",  # 注意路径变化
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: System :: Filesystems",
        "Topic :: Utilities",
        "Environment :: Console",
    ],
    python_requires=">=3.9",
)