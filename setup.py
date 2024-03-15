import os
import re

from setuptools import setup, find_packages

v = open(
    os.path.join(os.path.dirname(__file__), "sqlalchemy_mssql2k", "__init__.py")
)
VERSION = re.compile(r'.*__version__ = "(.*?)"', re.S).match(v.read()).group(1)
v.close()

readme = os.path.join(os.path.dirname(__file__), "README.rst")

setup(
    name="sqlalchemy-mssql2k",
    version=VERSION,
    description="SQLAlchemy dialect for MS SQL 2000",
    long_description=open(readme).read(),
    long_description_content_type="text/x-rst",
    url="https://github.com/bestlong/sqlalchemy-mssql2k",
    author="Shao Yu-Lung (Allen)",
    author_email="bestlong168@gmail.com",
    license="MIT",
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Operating System :: OS Independent",
        "Topic :: Database :: Front-Ends",
    ],
    keywords="SQLAlchemy Microsoft SQL 2000",
    project_urls={
        "Documentation": "https://github.com/bestlong/sqlalchemy-mssql2k/wiki",
        "Source": "https://github.com/bestlong/sqlalchemy-mssql2k",
        "Tracker": "https://github.com/bestlong/sqlalchemy-mssql2k/issues",
    },
    packages=find_packages(include=["sqlalchemy_mssql2k"]),
    include_package_data=True,
    install_requires=["SQLAlchemy>=2.0.0", "pyodbc>=4.0.27"],
    zip_safe=False,
    entry_points={
        "sqlalchemy.dialects": [
            "mssql2k.pymssql = sqlalchemy_mssql2k.pymssql:Mssql2kDialect_pyodbc",
        ]
    },
)
