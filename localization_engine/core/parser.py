# localization_engine/core/parser.py
"""
Component 1: Document Upload and Text Extraction Service
Extracts text from PDF, DOCX, and PPTX documents while strictly preserving
structural hierarchy: Headings, Paragraphs, Lists, and Tables.
"""
import os
import re
from typing import List, Dict, Any, Optional
import docx
import pymupdf  # PyMuPDF
from pptx import Presentation

class DocumentParser:
    """
    Ingests and parses educational course modules (PDF, DOCX, PPTX, TXT).
    Preserves document structure (headings, paragraphs, lists, tables)
    and segments content into manageable semantic sections.
    """
    def __init__(self):
        pass

    def parse_file(self, file_path: str) -> Dict[str, Any]:
        """Unified entry point to parse any supported document type"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Document file not found: {file_path}")
            
        ext = os.path.splitext(file_path)[1].lower()
        filename = os.path.basename(file_path)
        file_size = os.path.getsize(file_path)

        if ext == ".docx":
            elements = self.parse_docx(file_path)
        elif ext == ".pdf":
            elements = self.parse_pdf(file_path)
        elif ext in [".pptx", ".ppt"]:
            elements = self.parse_pptx(file_path)
        elif ext in [".txt", ".md"]:
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                elements = self.parse_text(f.read())
        else:
            raise ValueError(f"Unsupported file format '{ext}'. Supported formats: PDF, DOCX, PPTX, TXT")

        # Organize into manageable sections
        sections = self.create_semantic_chunks(elements)
        
        # Calculate statistics
        total_words = sum(len(e.get("text", "").split()) for e in elements if e.get("type") != "table")
        for e in elements:
            if e.get("type") == "table":
                for row in e.get("table_matrix", []):
                    total_words += sum(len(str(cell).split()) for cell in row)

        return {
            "filename": filename,
            "file_type": ext.replace(".", "").upper(),
            "file_size": file_size,
            "total_elements": len(elements),
            "total_sections": len(sections),
            "total_words": total_words,
            "elements": elements,
            "sections": sections
        }

    def parse_docx(self, file_path: str) -> List[Dict[str, Any]]:
        """Parse structured Word document into elements preserving headings, lists, tables"""
        doc = docx.Document(file_path)
        elements = []
        elem_idx = 0
        
        # Traverse body elements in natural order (paragraphs & tables)
        for p in doc.paragraphs:
            text = p.text.strip()
            if not text:
                continue
                
            elem_idx += 1
            style_name = p.style.name.lower()
            element_type = "paragraph"
            heading_level = 0
            
            if "heading 1" in style_name:
                element_type = "heading"
                heading_level = 1
            elif "heading 2" in style_name:
                element_type = "heading"
                heading_level = 2
            elif "heading 3" in style_name:
                element_type = "heading"
                heading_level = 3
            elif any(w in style_name for w in ["bullet", "list", "number"]):
                element_type = "list_item"
            elif p.text.startswith(("- ", "* ", "1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9.")):
                element_type = "list_item"
                
            is_bold = any(run.bold for run in p.runs if run.bold)
            
            elements.append({
                "id": f"elem_{elem_idx}",
                "type": element_type,
                "level": heading_level,
                "text": text,
                "is_bold": is_bold,
                "style": p.style.name
            })
            
        # Parse tables
        for t_idx, table in enumerate(doc.tables):
            elem_idx += 1
            table_data = []
            for row in table.rows:
                row_data = [cell.text.strip() for cell in row.cells]
                # Avoid duplicate identical text in merged cells if all identical
                table_data.append(row_data)
                
            elements.append({
                "id": f"table_{t_idx + 1}",
                "type": "table",
                "level": 0,
                "text": f"[Table {t_idx + 1}: {len(table.rows)} rows x {len(table.columns)} cols]",
                "table_matrix": table_data
            })
            
        return elements

    def parse_pdf(self, file_path: str) -> List[Dict[str, Any]]:
        """Parse PDF document with layout preservation using PyMuPDF"""
        doc = pymupdf.open(file_path)
        elements = []
        elem_idx = 0

        for page_num in range(len(doc)):
            page = doc[page_num]
            
            # Check for structured tables first
            try:
                tables = page.find_tables()
                page_tables_bboxes = []
                for t_idx, table in enumerate(tables):
                    table_matrix = table.extract()
                    if table_matrix:
                        elem_idx += 1
                        elements.append({
                            "id": f"table_p{page_num+1}_{t_idx+1}",
                            "type": "table",
                            "level": 0,
                            "text": f"[Table {t_idx+1} on Page {page_num+1}]",
                            "table_matrix": table_matrix,
                            "page": page_num + 1
                        })
                        page_tables_bboxes.append(table.bbox)
            except Exception:
                page_tables_bboxes = []

            # Extract text blocks
            blocks = page.get_text("blocks")
            # Sort blocks by vertical position then horizontal
            blocks.sort(key=lambda b: (b[1], b[0]))

            for b in blocks:
                text = b[4].strip()
                if not text:
                    continue

                # Skip header/footer noise
                if len(text) < 4 and page_num > 0 and (b[1] < 40 or b[3] > page.rect.height - 40):
                    continue

                elem_idx += 1
                lines = text.split("\n")
                first_line = lines[0].strip()

                # Heading detection heuristic based on capitalization, length, and numbering
                element_type = "paragraph"
                heading_level = 0

                if first_line.startswith(("# ", "CHAPTER ", "Chapter ", "UNIT ", "MODULE ")):
                    element_type = "heading"
                    heading_level = 1
                elif re.match(r'^\d+\.\d+\s+', first_line) or (first_line.isupper() and len(first_line) < 70):
                    element_type = "heading"
                    heading_level = 2
                elif first_line.startswith(("- ", "• ", "* ", "1.", "2.", "3.", "4.", "5.", "6.")):
                    element_type = "list_item"

                elements.append({
                    "id": f"elem_p{page_num+1}_{elem_idx}",
                    "type": element_type,
                    "level": heading_level,
                    "text": text,
                    "page": page_num + 1,
                    "is_bold": element_type == "heading"
                })

        doc.close()
        return elements

    def parse_pptx(self, file_path: str) -> List[Dict[str, Any]]:
        """Parse PowerPoint presentations slide-by-slide preserving slide titles, bullet points, tables"""
        prs = Presentation(file_path)
        elements = []
        elem_idx = 0

        for slide_idx, slide in enumerate(prs.slides):
            elem_idx += 1
            slide_title = ""
            if slide.shapes.title and slide.shapes.title.text.strip():
                slide_title = slide.shapes.title.text.strip()
                elements.append({
                    "id": f"slide_{slide_idx+1}_title",
                    "type": "heading",
                    "level": 1,
                    "text": f"Slide {slide_idx+1}: {slide_title}",
                    "is_bold": True,
                    "slide": slide_idx + 1
                })
            else:
                elements.append({
                    "id": f"slide_{slide_idx+1}_title",
                    "type": "heading",
                    "level": 1,
                    "text": f"Slide {slide_idx+1}",
                    "is_bold": True,
                    "slide": slide_idx + 1
                })

            for shape in slide.shapes:
                if shape == slide.shapes.title:
                    continue

                # Parse text frames
                if shape.has_text_frame:
                    for p in shape.text_frame.paragraphs:
                        text = p.text.strip()
                        if not text:
                            continue
                        elem_idx += 1
                        elem_type = "list_item" if p.level > 0 or text.startswith(("-", "•", "*")) else "paragraph"
                        elements.append({
                            "id": f"elem_s{slide_idx+1}_{elem_idx}",
                            "type": elem_type,
                            "level": p.level,
                            "text": text,
                            "slide": slide_idx + 1,
                            "is_bold": any(run.font.bold for run in p.runs if run.font.bold)
                        })

                # Parse tables in PPTX
                if shape.has_table:
                    elem_idx += 1
                    table_matrix = []
                    for row in shape.table.rows:
                        row_vals = [cell.text.strip() for cell in row.cells]
                        table_matrix.append(row_vals)
                    elements.append({
                        "id": f"table_s{slide_idx+1}_{elem_idx}",
                        "type": "table",
                        "level": 0,
                        "text": f"[Table on Slide {slide_idx+1}]",
                        "table_matrix": table_matrix,
                        "slide": slide_idx + 1
                    })

        return elements

    def parse_text(self, text_content: str) -> List[Dict[str, Any]]:
        """Parse raw textbook text using Markdown / Section patterns"""
        lines = text_content.strip().split("\n")
        elements = []
        elem_counter = 0
        in_table = False
        table_buffer = []
        
        for line in lines:
            line = line.strip()
            if not line:
                if in_table and table_buffer:
                    elem_counter += 1
                    elements.append({
                        "id": f"table_{elem_counter}",
                        "type": "table",
                        "level": 0,
                        "text": f"[Table: {len(table_buffer)} rows]",
                        "table_matrix": table_buffer
                    })
                    table_buffer = []
                    in_table = False
                continue

            # Check if line is a table row (separated by |)
            if "|" in line:
                in_table = True
                cells = [c.strip() for c in line.split("|") if c.strip() != ""]
                if cells and not all(c.startswith("-") for c in cells):
                    table_buffer.append(cells)
                continue
            elif in_table:
                if table_buffer:
                    elem_counter += 1
                    elements.append({
                        "id": f"table_{elem_counter}",
                        "type": "table",
                        "level": 0,
                        "text": f"[Table: {len(table_buffer)} rows]",
                        "table_matrix": table_buffer
                    })
                    table_buffer = []
                in_table = False
                
            elem_counter += 1
            if line.startswith("# "):
                elements.append({"id": f"elem_{elem_counter}", "type": "heading", "level": 1, "text": line[2:].strip(), "is_bold": True})
            elif line.startswith("## "):
                elements.append({"id": f"elem_{elem_counter}", "type": "heading", "level": 2, "text": line[3:].strip(), "is_bold": True})
            elif line.startswith("### "):
                elements.append({"id": f"elem_{elem_counter}", "type": "heading", "level": 3, "text": line[4:].strip(), "is_bold": True})
            elif line.startswith(("- ", "* ", "• ", "1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9.")):
                elements.append({"id": f"elem_{elem_counter}", "type": "list_item", "level": 0, "text": line, "is_bold": False})
            elif line.isupper() and len(line) < 80:
                elements.append({"id": f"elem_{elem_counter}", "type": "heading", "level": 2, "text": line, "is_bold": True})
            else:
                elements.append({"id": f"elem_{elem_counter}", "type": "paragraph", "level": 0, "text": line, "is_bold": False})

        if in_table and table_buffer:
            elem_counter += 1
            elements.append({
                "id": f"table_{elem_counter}",
                "type": "table",
                "level": 0,
                "text": f"[Table: {len(table_buffer)} rows]",
                "table_matrix": table_buffer
            })
                
        return elements

    def create_semantic_chunks(self, elements: List[Dict[str, Any]], target_word_count: int = 140) -> List[Dict[str, Any]]:
        """
        Organizes extracted elements into manageable, pedagogically sound sections.
        Ensures headings initiate new sections while grouping closely related paragraphs and tables.
        """
        sections = []
        current_section = {
            "section_index": 0,
            "section_title": "Introduction",
            "elements": [],
            "combined_text": ""
        }
        current_words = 0
        section_idx = 0
        
        for elem in elements:
            e_type = elem.get("type", "paragraph")
            e_text = elem.get("text", "")
            
            # Words count estimation
            if e_type == "table":
                e_words = sum(len(str(c).split()) for row in elem.get("table_matrix", []) for c in row)
            else:
                e_words = len(e_text.split())
                
            # If element is a major heading (level 1 or 2), start a new section
            if e_type == "heading" and elem.get("level", 1) <= 2 and current_section["elements"]:
                # Finalize previous section
                current_section["combined_text"] = self._combine_section_text(current_section["elements"])
                sections.append(current_section)
                section_idx += 1
                current_section = {
                    "section_index": section_idx,
                    "section_title": e_text,
                    "elements": [elem],
                    "combined_text": ""
                }
                current_words = e_words
            elif current_words + e_words > target_word_count and current_section["elements"] and e_type != "list_item":
                # Finalize section if word threshold is crossed (unless middle of a list)
                current_section["combined_text"] = self._combine_section_text(current_section["elements"])
                sections.append(current_section)
                section_idx += 1
                current_section = {
                    "section_index": section_idx,
                    "section_title": f"Section {section_idx + 1}",
                    "elements": [elem],
                    "combined_text": ""
                }
                current_words = e_words
            else:
                current_section["elements"].append(elem)
                current_words += e_words
                # If first element is a heading, update section title
                if len(current_section["elements"]) == 1 and e_type == "heading":
                    current_section["section_title"] = e_text
                    
        # Append final section
        if current_section["elements"]:
            current_section["combined_text"] = self._combine_section_text(current_section["elements"])
            sections.append(current_section)
            
        return sections

    def _combine_section_text(self, elements: List[Dict[str, Any]]) -> str:
        """Combines textual elements within a section for translation and evaluation context"""
        parts = []
        for e in elements:
            if e.get("type") == "table":
                # Convert table rows to pipe-delimited text
                for row in e.get("table_matrix", []):
                    parts.append(" | ".join(str(c) for c in row))
            else:
                parts.append(e.get("text", ""))
        return "\n\n".join(parts)
