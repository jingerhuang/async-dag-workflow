from setuptools import setup, find_packages
import os


# 读取 README 内容作为长描述
def read_readme():
    readme_path = os.path.join(os.path.dirname(__file__), "README.md")
    if os.path.exists(readme_path):
        with open(readme_path, "r", encoding="utf-8") as f:
            return f.read()
    return ""


setup(
    name="async-dag-workflow",
    version="0.1.0",
    author="jingerhuang",
    author_email="async_dag_workflow@163.com",
    description="A lightweight, async-native DAG workflow engine for AI Agents and real-time applications.",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/jingerhuang/async-dag-workflow",
    py_modules=["dag_engine"],
    packages=find_packages(exclude=["examples*", "Nodes*", "tests*"]),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.7",
    install_requires=[],  # 核心引擎零依赖
    keywords="dag workflow asyncio async parallel",
    project_urls={
        "Bug Tracker": "https://github.com/jingerhuang/async-dag-workflow/issues",
        "Documentation": "https://github.com/jingerhuang/async-dag-workflow#readme",
        "Source Code": "https://github.com/jingerhuang/async-dag-workflow",
    },
)
