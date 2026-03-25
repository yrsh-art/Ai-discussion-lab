"""arXiv 论文搜索和获取客户端"""
import httpx
import xml.etree.ElementTree as ET
from dataclasses import dataclass


@dataclass
class ArxivPaper:
    """arXiv 论文信息"""
    arxiv_id: str
    title: str
    authors: list[str]
    abstract: str
    published: str
    pdf_url: str
    categories: list[str]


class ArxivClient:
    """arXiv API 客户端"""
    BASE_URL = "http://export.arxiv.org/api/query"

    def __init__(self) -> None:
        """初始化 arXiv 客户端"""
        self.client = httpx.AsyncClient(timeout=30.0)

    async def search(self, query: str, max_results: int = 5) -> list[ArxivPaper]:
        """搜索 arXiv 论文

        Args:
            query: 搜索关键词
            max_results: 最大返回结果数

        Returns:
            论文列表

        Raises:
            httpx.HTTPStatusError: HTTP 请求失败时抛出
        """
        params = {
            "search_query": f"all:{query}",
            "start": 0,
            "max_results": max_results,
            "sortBy": "relevance",
            "sortOrder": "descending"
        }
        response = await self.client.get(self.BASE_URL, params=params)
        response.raise_for_status()
        return self._parse_response(response.text)

    async def get_paper(self, arxiv_id: str) -> ArxivPaper | None:
        """通过 arXiv ID 获取论文信息

        Args:
            arxiv_id: arXiv 论文 ID，支持多种格式

        Returns:
            论文对象，未找到时返回 None

        Raises:
            httpx.HTTPStatusError: HTTP 请求失败时抛出
        """
        # 清理 arxiv_id（移除版本号、URL 前缀等）
        clean_id = arxiv_id.strip()
        if "arxiv.org" in clean_id:
            clean_id = clean_id.split("/")[-1]
        if clean_id.startswith("abs/"):
            clean_id = clean_id[4:]
        clean_id = clean_id.split("v")[0] if "v" in clean_id.split(".")[-1] else clean_id

        params = {"id_list": clean_id}
        response = await self.client.get(self.BASE_URL, params=params)
        response.raise_for_status()
        papers = self._parse_response(response.text)
        return papers[0] if papers else None

    def _parse_response(self, xml_text: str) -> list[ArxivPaper]:
        """解析 arXiv API XML 响应

        Args:
            xml_text: arXiv API 返回的 XML 文本

        Returns:
            解析后的论文列表
        """
        ns = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
        root = ET.fromstring(xml_text)
        papers = []

        for entry in root.findall("atom:entry", ns):
            title_el = entry.find("atom:title", ns)
            if title_el is None or title_el.text is None:
                continue

            # 规范化标题（移除多余空白）
            title = " ".join(title_el.text.strip().split())

            # 提取作者列表
            authors = []
            for author in entry.findall("atom:author", ns):
                name = author.find("atom:name", ns)
                if name is not None and name.text:
                    authors.append(name.text.strip())

            # 提取摘要
            abstract_el = entry.find("atom:summary", ns)
            abstract = " ".join(abstract_el.text.strip().split()) if abstract_el is not None and abstract_el.text else ""

            # 提取发布日期
            published_el = entry.find("atom:published", ns)
            published = published_el.text.strip() if published_el is not None and published_el.text else ""

            # 获取 PDF 链接
            pdf_url = ""
            for link in entry.findall("atom:link", ns):
                if link.get("title") == "pdf":
                    pdf_url = link.get("href", "")
                    break

            # 获取 arXiv ID
            id_el = entry.find("atom:id", ns)
            arxiv_id = id_el.text.strip().split("/abs/")[-1] if id_el is not None and id_el.text else ""

            # 获取分类标签
            categories = []
            for cat in entry.findall("atom:category", ns):
                term = cat.get("term")
                if term:
                    categories.append(term)

            papers.append(ArxivPaper(
                arxiv_id=arxiv_id,
                title=title,
                authors=authors,
                abstract=abstract,
                published=published,
                pdf_url=pdf_url,
                categories=categories
            ))

        return papers

    async def close(self) -> None:
        """关闭 HTTP 客户端连接"""
        await self.client.aclose()
