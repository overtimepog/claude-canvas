"""
File format conversion utilities.

NotebookLM accepts: .pdf, .docx
Convert everything else (.pptx, .ppt, .xlsx, .xls, .html, etc.) to PDF.
"""

import os
import shutil
import subprocess

# Extensions that NotebookLM accepts natively — no conversion needed
NATIVE_FORMATS = {".pdf", ".docx"}

# Extensions we can convert to PDF via LibreOffice
CONVERTIBLE = {".pptx", ".ppt", ".xlsx", ".xls", ".doc", ".odt", ".ods", ".odp", ".html", ".htm"}


def find_soffice():
    """Find LibreOffice soffice binary."""
    for path in ["/opt/homebrew/bin/soffice", "/usr/local/bin/soffice", "/usr/bin/soffice"]:
        if os.path.exists(path):
            return path
    return shutil.which("soffice") or shutil.which("libreoffice")


SOFFICE = find_soffice()


def needs_conversion(filepath):
    """Check if a file needs PDF conversion for NotebookLM compatibility."""
    ext = os.path.splitext(filepath)[1].lower()
    return ext in CONVERTIBLE


def to_pdf(src_path, outdir=None):
    """Convert any supported file to PDF using LibreOffice. Returns pdf path or None."""
    if not SOFFICE:
        return None
    if outdir is None:
        outdir = os.path.dirname(src_path)
    os.makedirs(outdir, exist_ok=True)
    try:
        subprocess.run(
            [SOFFICE, "--headless", "--convert-to", "pdf", "--outdir", outdir, src_path],
            capture_output=True, timeout=120,
        )
        pdf_name = os.path.splitext(os.path.basename(src_path))[0] + ".pdf"
        pdf_path = os.path.join(outdir, pdf_name)
        if os.path.exists(pdf_path):
            return pdf_path
    except Exception:
        pass
    return None


# Keep backward compat alias
pptx_to_pdf = to_pdf
