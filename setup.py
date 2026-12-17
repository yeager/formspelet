#!/usr/bin/env python3

from setuptools import setup, find_packages

setup(
    data_files=[("share/icons/hicolor/scalable/apps", ['data/icons/org.example.formspelet.svg']),
                ("share/applications", ['data/org.example.formspelet.desktop'])],
    name="formspelet",
    version="1.0.0",
    description="Shape & Color Game - Visual school schedule builder for children",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="Your Name",
    author_email="your.email@example.com",
    url="https://github.com/yeager/formspelet",
    packages=find_packages(),
    package_dir={"": "src"},
    entry_points={
        "console_scripts": [
            "formspelet=main:main",
        ],
    },
    install_requires=[
        "pygobject",
        "requests",
    ],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: X11 Applications :: GTK",
        "Intended Audience :: Education",
        "License :: OSI Approved :: GNU General Public License v3 (GPLv3)",
        "Operating System :: POSIX :: Linux",
        "Programming Language :: Python :: 3",
        "Topic :: Education",
        "Topic :: Multimedia :: Graphics :: Viewers",
    ],
    python_requires=">=3.8",
)