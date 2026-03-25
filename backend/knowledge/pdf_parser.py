"""PDF 文档解析器"""
import logging

logger = logging.getLogger(__name__)


class PDFParser:
    """PDF 解析器 - 使用 PyMuPDF 提取文本"""

    @staticmethod
    def extract_text(pdf_bytes: bytes, max_pages: int = 50) -> str:
        """从 PDF 字节中提取文本

        Args:
            pdf_bytes: PDF 文件的字节内容
            max_pages: 最大解析页数，防止处理超大文件

        Returns:
            提取的文本内容，按页分隔

        Raises:
            ImportError: 当 PyMuPDF 未安装时提示安装
        """
        try:
            import fitz  # PyMuPDF
        except ImportError:
            logger.error("PyMuPDF 未安装，请运行 pip install pymupdf")
            return ""

        try:
            # 从字节流打开 PDF 文档
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            text_parts = []

            # 逐页提取文本
            for page_num in range(min(len(doc), max_pages)):
                page = doc[page_num]
                text = page.get_text()
                if text.strip():
                    text_parts.append(f"--- 第 {page_num + 1} 页 ---\n{text}")

            doc.close()
            return "\n\n".join(text_parts)
        except Exception as e:
            logger.error(f"PDF 解析失败: {e}")
            return ""

    @staticmethod
    async def extract_from_url(url: str) -> str:
        """从 URL 下载并解析 PDF

        Args:
            url: PDF 文件的 URL 地址

        Returns:
            提取的文本内容

        Raises:
            httpx.HTTPStatusError: HTTP 请求失败时抛出
        """
        import httpx

        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.get(url)
                response.raise_for_status()
                return PDFParser.extract_text(response.content)
        except Exception as e:
            logger.error(f"从 URL 下载 PDF 失败: {e}")
            return ""
