
import pymupdf


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Extract text from all pages of a PDF.
    """

    document = pymupdf.open(
        stream=file_bytes,
        filetype="pdf"
    )

    try:
        pages = []

        for page in document:
            page_text = page.get_text()
            pages.append(page_text)

        extracted_text = "\n".join(pages).strip()

        if not extracted_text:
            raise ValueError(
                "No readable text found in the PDF"
            )

        return extracted_text

    finally:
        document.close()
