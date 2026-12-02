from setuptools import setup,find_packages
setup(name="climate-audit",version="0.1.0",
      description="Reusable climate data quality checks",
      packages=find_packages(),python_requires=">=3.9",
      install_requires=["pandas>=2.0","numpy>=1.24"])
