"""
File classification — determines folder placement and output naming.
"""

import re


def classify(module_name, title, filename):
    """Return (subfolder, clean_output_name_without_ext)."""
    tl = title.lower()
    ml = module_name.lower()

    # Extract sprint/lesson/week number for prefix
    prefix = ""
    week = re.search(r"week\s+(\d+)", ml)
    lesson = re.search(r"lesson\s+(\d+\.\d+)", ml)
    sprint = re.search(r"sprint\s*0?(\d+)", ml)
    if week:
        prefix = f"W{week.group(1)}"
    elif lesson:
        prefix = lesson.group(1).replace(".", "_")
    elif sprint:
        prefix = f"S{sprint.group(1)}"

    # Determine folder + type label
    is_pdf = filename.lower().endswith(".pdf")
    is_ppt = "ppt" in tl or filename.endswith((".pptx", ".ppt"))

    if is_ppt:
        folder, ftype = "Lectures", "Lecture"
    elif "brief" in tl:
        folder, ftype = "Briefs", "Brief"
    elif "lab" in tl or "assignment" in tl:
        folder, ftype = "Assignments", "Assignment"
    elif "context narrative" in tl:
        folder, ftype = "Readings", "Reading"
    elif "exam" in ml or "essay" in tl:
        folder, ftype = "Assignments", "Assignment"
    elif "reading" in tl or "article" in tl:
        folder, ftype = "Readings", "Reading"
    elif is_pdf and not is_ppt:
        # PDFs that aren't lectures are most likely readings
        folder, ftype = "Readings", "Reading"
    elif filename.endswith((".xlsx", ".xls", ".csv")):
        folder, ftype = "Other", "Data"
    elif "accessible" in tl:
        folder, ftype = "Other", "Accessible"
    else:
        folder, ftype = "Other", "Other"

    # Strip file extensions from title before cleaning
    clean = re.sub(r"\.(pptx?|docx?|xlsx?|pdf|csv|mp4|html)$", "", title, flags=re.IGNORECASE)
    clean = re.sub(r"[^\w\s-]", "", clean).strip()
    clean = re.sub(r"\s+", "_", clean)
    out = f"{prefix}_{ftype}_{clean}" if prefix else f"{ftype}_{clean}"
    return folder, out
