"""acadwrite — academic writing quality toolkit.

Metrics, AI-style detection, humanization briefs, and QA gates for
undergraduate academic writing. Pure Python 3 stdlib.

Research backing: ~/.hermes/academic-writing/research/
"""
import os

__version__ = "2.0.1"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")
RESEARCH_DIR = os.path.join(ROOT, "research")
