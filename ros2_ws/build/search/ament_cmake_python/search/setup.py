from setuptools import find_packages
from setuptools import setup

setup(
    name='search',
    version='1.0.3',
    packages=find_packages(
        include=('search', 'search.*')),
)
