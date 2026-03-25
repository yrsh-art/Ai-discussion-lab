"""知识管理模块

提供论文搜索、PDF解析和摘要生成功能
"""

from backend.knowledge.arxiv_client import ArxivClient, ArxivPaper
from backend.knowledge.pdf_parser import PDFParser
from backend.knowledge.summarizer import PaperSummarizer

__all__ = [
    "ArxivClient",
    "ArxivPaper",
    "PDFParser",
    "PaperSummarizer",
]
