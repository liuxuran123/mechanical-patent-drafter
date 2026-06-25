#!/usr/bin/env python3
"""
generate_docx.py - 将 Markdown 格式的专利文件转换为 Word 文档
用法: python generate_docx.py <input.md> [output.docx]
依赖: pip install python-docx
"""

import sys
import re
import os

def check_dependencies():
    try:
        import docx
        return True
    except ImportError:
        print("请先安装依赖: pip install python-docx")
        return False

def convert_patent_md_to_docx(md_path: str, docx_path: str = None):
    """将专利Markdown文件转换为Word文档"""
    if not check_dependencies():
        sys.exit(1)
    
    from docx import Document
    from docx.shared import Pt, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    
    if not os.path.exists(md_path):
        print(f"错误：找不到文件 {md_path}")
        sys.exit(1)
    
    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if docx_path is None:
        docx_path = os.path.splitext(md_path)[0] + '.docx'
    
    doc = Document()
    
    # 设置页面边距
    section = doc.sections[0]
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.17)
    section.right_margin = Cm(3.17)
    
    # 设置默认字体
    doc.styles['Normal'].font.name = '宋体'
    doc.styles['Normal'].font.size = Pt(12)
    doc.styles['Normal'].element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    
    lines = content.split('\n')
    
    HEADING1_PATTERN = re.compile(r'^# (.+)')
    HEADING2_PATTERN = re.compile(r'^## (.+)')
    HEADING3_PATTERN = re.compile(r'^### (.+)')
    PARA_NUM_PATTERN = re.compile(r'^\[(\d{4})\] (.+)')
    BOLD_PATTERN = re.compile(r'\*\*(.+?)\*\*')
    HR_PATTERN = re.compile(r'^---+$')
    
    for line in lines:
        line = line.rstrip()
        
        if not line:
            continue
        
        # 水平分隔线 - 跳过
        if HR_PATTERN.match(line):
            continue
        
        # 一级标题（发明名称/文件类型）
        m = HEADING1_PATTERN.match(line)
        if m:
            title_text = m.group(1).strip()
            p = doc.add_heading(title_text, level=1)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                run.font.name = '黑体'
                run.font.size = Pt(16)
            continue
        
        # 二级标题（如"技术领域"等章节）
        m = HEADING2_PATTERN.match(line)
        if m:
            title_text = m.group(1).strip()
            p = doc.add_heading(title_text, level=2)
            for run in p.runs:
                run.font.name = '黑体'
                run.font.size = Pt(14)
            continue
        
        # 三级标题
        m = HEADING3_PATTERN.match(line)
        if m:
            title_text = m.group(1).strip()
            p = doc.add_heading(title_text, level=3)
            for run in p.runs:
                run.font.name = '黑体'
                run.font.size = Pt(13)
            continue
        
        # 带段落编号的正文
        m = PARA_NUM_PATTERN.match(line)
        if m:
            para_num = f"[{m.group(1)}]"
            para_text = m.group(2)
            p = doc.add_paragraph()
            # 段落编号加粗
            run_num = p.add_run(para_num + " ")
            run_num.bold = True
            run_num.font.name = '宋体'
            run_num.font.size = Pt(12)
            # 正文
            run_text = p.add_run(para_text)
            run_text.font.name = '宋体'
            run_text.font.size = Pt(12)
            continue
        
        # 权利要求书各项（以数字加句点开头）
        claim_match = re.match(r'^(\d+)\. (.+)', line)
        if claim_match:
            p = doc.add_paragraph()
            p.paragraph_format.first_line_indent = Cm(0)
            run = p.add_run(line)
            run.font.name = '宋体'
            run.font.size = Pt(12)
            continue
        
        # 粗体文本处理（**xxx**）
        if '**' in line:
            p = doc.add_paragraph()
            parts = BOLD_PATTERN.split(line)
            for i, part in enumerate(parts):
                if i % 2 == 0:
                    run = p.add_run(part)
                    run.font.name = '宋体'
                    run.font.size = Pt(12)
                else:
                    run = p.add_run(part)
                    run.bold = True
                    run.font.name = '黑体'
                    run.font.size = Pt(12)
            continue
        
        # 普通段落
        p = doc.add_paragraph(line)
        p.style.font.name = '宋体'
        p.style.font.size = Pt(12)
    
    doc.save(docx_path)
    print(f"✅ Word文档已生成：{docx_path}")
    return docx_path


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python generate_docx.py <input.md> [output.docx]")
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    convert_patent_md_to_docx(input_path, output_path)
