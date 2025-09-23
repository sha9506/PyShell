#!/usr/bin/env python3
"""Setup script for PyShell package."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="pyshell",
    version="0.1.0",
    author="sha9506",
    author_email="",
    description="A Python-based shell application for file system operations and system monitoring",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/sha9506/PyShell",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: System :: Shells",
        "Topic :: System :: Systems Administration",
        "Topic :: Utilities",
    ],
    python_requires=">=3.7",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "pyshell=pyshell.main:main",
        ],
    },
    keywords="shell, system monitoring, file operations, cli, terminal",
    project_urls={
        "Bug Reports": "https://github.com/sha9506/PyShell/issues",
        "Source": "https://github.com/sha9506/PyShell",
        "Documentation": "https://github.com/sha9506/PyShell/blob/main/docs/",
    },
)