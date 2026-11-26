# rebuilder.py
import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from typing import List, Dict, Any

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

class DocumentRebuilder:
    """
    Reconstructs the localized instructional document into publication-ready formats:
    1. Microsoft Word (.docx) with typography, borders, and structured tables.
    2. Adobe Portable Document Format (.pdf) using ReportLab with authentic Devanagari 
       and Gurmukhi TrueType rendering for Hindi, Punjabi, and other Indic scripts.
    """
    def __init__(self):
        self._fonts_registered = False
        self._init_pdf_fonts()

    def _init_pdf_fonts(self):
        """Registers system TrueType fonts for Devanagari and Gurmukhi rendering"""
        if self._fonts_registered:
            return

        # Font locations on macOS / Linux fallback
        font_candidates = {
            "Devanagari": [
                ("/System/Library/Fonts/Supplemental/DevanagariMT.ttc", 0),
                ("/System/Library/Fonts/Supplemental/ITFDevanagari.ttc", 0),
                ("/System/Library/Fonts/Supplemental/Devanagari Sangam MN.ttc", 0),
                ("/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf", None)
            ],
            "Gurmukhi": [
                ("/System/Library/Fonts/Supplemental/Gurmukhi.ttf", None),
                ("/System/Library/Fonts/Supplemental/Gurmukhi Sangam MN.ttc", 0),
                ("/usr/share/fonts/truetype/noto/NotoSansGurmukhi-Regular.ttf", None)
            ]
        }

        for font_alias, paths in font_candidates.items():
            for path, sub_idx in paths:
                if os.path.exists(path):
                    try:
                        if sub_idx is not None:
                            pdfmetrics.registerFont(TTFont(font_alias, path, subfontIndex=sub_idx))
                        else:
                            pdfmetrics.registerFont(TTFont(font_alias, path))
                        break
                    except Exception as e:
                        print(f"Font registration warning ({font_alias}): {e}")

        self._fonts_registered = True

    def export_to_docx(self, 
                       sections: List[Dict[str, Any]], 
                       output_path: str, 
                       title: str = "Localized Technical Course",
                       target_lang: str = "hi") -> str:
        """
        Compiles localized sections into a formatted Word (.docx) document.
        """
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        doc = docx.Document()
        
        # 1-inch margins
        for section in doc.sections:
            section.top_margin = Inches(1.0)
            section.bottom_margin = Inches(1.0)
            section.left_margin = Inches(1.0)
            section.right_margin = Inches(1.0)

        # Header metadata block
        p_hdr = doc.add_paragraph()
        p_hdr.paragraph_format.space_before = Pt(0)
        p_hdr.paragraph_format.space_after = Pt(4)
        r_sub = p_hdr.add_run("MINISTRY OF SKILL DEVELOPMENT AND ENTREPRENEURSHIP (MSDE) | SIH25203")
        r_sub.font.name = "Arial"
        r_sub.font.size = Pt(8.5)
        r_sub.font.color.rgb = RGBColor(100, 116, 139)
        r_sub.bold = True

        # Document Title
        p_title = doc.add_paragraph()
        p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_title.paragraph_format.space_before = Pt(8)
        p_title.paragraph_format.space_after = Pt(16)
        r_title = p_title.add_run(title)
        r_title.bold = True
        r_title.font.name = "Arial"
        r_title.font.size = Pt(16)
        r_title.font.color.rgb = RGBColor(15, 23, 42)

        for sec in sections:
            sec_type = sec.get("type", "paragraph")
            text = sec.get("localized_text") or sec.get("translated_text") or sec.get("text", "")

            if sec_type == "heading":
                level = sec.get("level", 1)
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(14 if level == 1 else 10)
                p.paragraph_format.space_after = Pt(4)
                p.paragraph_format.keep_with_next = True
                r = p.add_run(text)
                r.bold = True
                r.font.name = "Arial"
                r.font.size = Pt(14 if level == 1 else (12.5 if level == 2 else 11.5))
                r.font.color.rgb = RGBColor(30, 58, 138) if level == 1 else RGBColor(15, 23, 42)

            elif sec_type == "list_item":
                p = doc.add_paragraph(style='List Bullet')
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(3)
                p.paragraph_format.line_spacing = 1.25
                r = p.add_run(text)
                r.font.name = "Arial"
                r.font.size = Pt(10.5)
                r.font.color.rgb = RGBColor(30, 41, 59)

            elif sec_type == "table":
                matrix = sec.get("localized_matrix") or sec.get("table_matrix", [])
                if matrix and len(matrix) > 0 and len(matrix[0]) > 0:
                    tbl = doc.add_table(rows=len(matrix), cols=len(matrix[0]))
                    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
                    tbl.autofit = True
                    
                    borders_xml = f'''
                    <w:tblBorders {nsdecls("w")}>
                        <w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>
                        <w:left w:val="none"/>
                        <w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>
                        <w:right w:val="none"/>
                        <w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>
                        <w:insideV w:val="none"/>
                    </w:tblBorders>
                    '''
                    tbl._tbl.tblPr.append(parse_xml(borders_xml))

                    for r_i, row in enumerate(matrix):
                        for c_i, val in enumerate(row):
                            cell = tbl.cell(r_i, c_i)
                            p = cell.paragraphs[0]
                            p.paragraph_format.space_before = Pt(3)
                            p.paragraph_format.space_after = Pt(3)
                            if r_i == 0:
                                shd = f'<w:shd {nsdecls("w")} w:fill="1E3A8A"/>'
                                cell._tc.get_or_add_tcPr().append(parse_xml(shd))
                                r = p.add_run(str(val))
                                r.bold = True
                                r.font.name = "Arial"
                                r.font.size = Pt(9.5)
                                r.font.color.rgb = RGBColor(255, 255, 255)
                            else:
                                r = p.add_run(str(val))
                                r.font.name = "Arial"
                                r.font.size = Pt(9.0)
                                r.font.color.rgb = RGBColor(30, 41, 59)
                    
                    p_sp = doc.add_paragraph()
                    p_sp.paragraph_format.space_before = Pt(4)
                    p_sp.paragraph_format.space_after = Pt(4)

            else:
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.space_before = Pt(3)
                p.paragraph_format.space_after = Pt(6)
                p.paragraph_format.line_spacing = 1.35
                r = p.add_run(text)
                r.font.name = "Arial"
                r.font.size = Pt(11)
                r.font.color.rgb = RGBColor(30, 41, 59)

        doc.save(output_path)
        return output_path

    def export_to_pdf(self, 
                      sections: List[Dict[str, Any]], 
                      output_path: str, 
                      title: str = "Localized Technical Course",
                      target_lang: str = "hi") -> str:
        """
        Compiles localized sections into a PDF document using ReportLab
        with authentic font metrics for Indic scripts.
        """
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        self._init_pdf_fonts()

        # Select font based on target language
        font_name = "Devanagari"
        if target_lang == "pa":
            font_name = "Gurmukhi"
        elif target_lang in ["en"]:
            font_name = "Helvetica"

        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            leftMargin=54,
            rightMargin=54,
            topMargin=54,
            bottomMargin=54
        )

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            'CourseTitle',
            parent=styles['Normal'],
            fontName=font_name,
            fontSize=16,
            leading=22,
            textColor=colors.HexColor('#0F172A'),
            alignment=1, # Center
            spaceAfter=14
        )

        meta_style = ParagraphStyle(
            'MetaHeader',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=8,
            leading=11,
            textColor=colors.HexColor('#64748B'),
            alignment=0,
            spaceAfter=8
        )

        h1_style = ParagraphStyle(
            'H1_Indic',
            parent=styles['Normal'],
            fontName=font_name,
            fontSize=13,
            leading=18,
            textColor=colors.HexColor('#1E3A8A'),
            spaceBefore=12,
            spaceAfter=6,
            keepWithNext=True
        )

        h2_style = ParagraphStyle(
            'H2_Indic',
            parent=styles['Normal'],
            fontName=font_name,
            fontSize=11.5,
            leading=16,
            textColor=colors.HexColor('#0F172A'),
            spaceBefore=9,
            spaceAfter=4,
            keepWithNext=True
        )

        body_style = ParagraphStyle(
            'Body_Indic',
            parent=styles['Normal'],
            fontName=font_name,
            fontSize=10,
            leading=15,
            textColor=colors.HexColor('#1E293B'),
            spaceBefore=3,
            spaceAfter=6
        )

        bullet_style = ParagraphStyle(
            'Bullet_Indic',
            parent=styles['Normal'],
            fontName=font_name,
            fontSize=10,
            leading=14,
            leftIndent=15,
            textColor=colors.HexColor('#1E293B'),
            spaceBefore=2,
            spaceAfter=3
        )

        table_header_style = ParagraphStyle(
            'TableHeader',
            parent=styles['Normal'],
            fontName=font_name,
            fontSize=9,
            leading=12,
            textColor=colors.white,
            alignment=1
        )

        table_cell_style = ParagraphStyle(
            'TableCell',
            parent=styles['Normal'],
            fontName=font_name,
            fontSize=8.5,
            leading=12,
            textColor=colors.HexColor('#1E293B')
        )

        story = []

        # Header metadata
        story.append(Paragraph("MINISTRY OF SKILL DEVELOPMENT AND ENTREPRENEURSHIP (MSDE) | SIH25203", meta_style))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#CBD5E1"), spaceAfter=10))

        # Title
        story.append(Paragraph(title, title_style))
        story.append(Spacer(1, 8))

        for sec in sections:
            sec_type = sec.get("type", "paragraph")
            text = sec.get("localized_text") or sec.get("translated_text") or sec.get("text", "")
            # Escape XML entities for ReportLab Paragraph
            safe_text = (text.replace("&", "&amp;")
                             .replace("<", "&lt;")
                             .replace(">", "&gt;"))

            if sec_type == "heading":
                level = sec.get("level", 1)
                st = h1_style if level == 1 else h2_style
                story.append(Paragraph(safe_text, st))

            elif sec_type == "list_item":
                story.append(Paragraph(f"• {safe_text}", bullet_style))

            elif sec_type == "table":
                matrix = sec.get("localized_matrix") or sec.get("table_matrix", [])
                if matrix and len(matrix) > 0:
                    table_data = []
                    for r_idx, row in enumerate(matrix):
                        row_data = []
                        for cell_val in row:
                            cell_str = str(cell_val).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                            st = table_header_style if r_idx == 0 else table_cell_style
                            row_data.append(Paragraph(cell_str, st))
                        table_data.append(row_data)

                    t = Table(table_data, colWidths=[500 / len(matrix[0])] * len(matrix[0]))
                    t.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E3A8A')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                        ('TOPPADDING', (0, 0), (-1, -1), 4),
                        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
                        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8FAFC')])
                    ]))
                    story.append(Spacer(1, 4))
                    story.append(t)
                    story.append(Spacer(1, 6))

            else:
                story.append(Paragraph(safe_text, body_style))

        doc.build(story)
        return output_path
