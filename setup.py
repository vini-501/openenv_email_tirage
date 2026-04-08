from setuptools import setup, find_packages

setup(
    name="email-triage-openenv",
    version="1.0.0",
    description="Real-world email classification and prioritization environment for AI agents",
    author="OpenEnv Developer",
    packages=find_packages(include=["env", "env.*", "server"]),
    python_requires=">=3.8",
    install_requires=[
        "openenv-core[core]>=0.2.1",
        "pydantic>=2.0.0",
        "pyyaml>=6.0",
        "numpy>=1.21.0",
        "typing-extensions>=4.0.0",
        "openai>=1.0.0",
        "streamlit>=1.28.0",
        "python-dotenv>=1.0.0",
    ],
    classifiers=[
        "Development Status :: 4 - Production",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    include_package_data=True,
)
