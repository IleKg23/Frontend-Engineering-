from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="productivity-suite",
    version="1.0.0",
    author="Keatlegile Kgaboesele",
    author_email="Keatlegile23.dev@protonmail.com",
    description="CLI productivity ecosystem: notes, tasks, timer, project tracker",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/zanele-dev/productivity-suite",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "click>=8.1.0",
        "rich>=13.0.0",
        "prompt-toolkit>=3.0.0",
        "sqlalchemy>=2.0.0",
        "sqlalchemy-utils>=0.41.0",
        "python-dotenv>=1.0.0",
        "markdown>=3.5.0",
        "dataclasses-json>=0.6.0",
    ],
    entry_points={
        "console_scripts": [
            "prosuite=cli:cli",
        ],
    },
)