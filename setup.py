"""
Setup configuration for redis_orm package.
For modern configuration, see pyproject.toml
"""

from setuptools import setup, find_packages

setup(
    name="redis_orm",
    version="1.0.1",
    packages=find_packages(exclude=["tests", "examples", "docs"]),
    python_requires=">=3.8",
    install_requires=[
        "redis>=4.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "pytest-cov>=4.0",
            "pytest-redis>=3.0",
            "black>=23.0",
            "ruff>=0.1.0",
            "mypy>=1.0",
            "types-redis",
        ],
    },
    package_data={
        "redis_orm": ["py.typed"],
    },
    include_package_data=True,
)
