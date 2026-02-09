from setuptools import setup, find_packages

setup(
    name="cafe-pos-system",
    version="1.0.0",
    description="Cafe POS System with Swiggy/Zomato Integration",
    author="Cafe POS Team",
    packages=find_packages(),
    install_requires=[
        "PyQt5>=5.15.0",
        "Flask>=3.0.0",
        "SQLAlchemy>=2.0.0",
        "requests>=2.31.0",
        "plyer>=2.1.0",
        "PyPDF2>=3.0.0",
        "pdfplumber>=0.10.0",
        "reportlab>=4.0.0",
        "qrcode>=7.4.0",
        "pyzbar>=0.1.9",
        "opencv-python>=4.8.0",
        "twilio>=8.10.0",
        "cryptography>=41.0.0",
        "python-dateutil>=2.8.0",
        "matplotlib>=3.8.0",
        "pandas>=2.1.0",
        "python-dotenv>=1.0.0",
    ],
    python_requires=">=3.8",
)
