#!/usr/bin/env python3
"""
generate_xml.py - 将 Markdown 格式的专利文件转换为符合 ST.36 格式的 XML 数据包
用法: python generate_xml.py <input.md> [output.xml]
输出格式：中国专利局专利申请ST.36标准XML（简化版）
"""

import sys
import re
import os
from datetime import datetime
import xml.etree.ElementTree as ET
from xml.dom import minidom


def extract_sections(md_content: str) -> dict:
    """从 Markdown 内容中提取各章节内容"""
    sections = {
        'title': '',
        'claims': [],
        'technical_field': '',
        'background': '',
        'invention_content': '',
        'description_of_drawings': '',
        'detailed_description': '',
        'abstract': '',
    }
    
    lines = md_content.split('\n')
    current_section = None
    current_content = []
    
    # 提取发明名称（第一个 ## 后面的内容）
    for line in lines:
        h1_match = re.match(r'^# (.+)', line)
        if h1_match:
            title = h1_match.group(1).strip()
            if title not in ['权 利 要 求 书', '说 明 书', '摘 要', '摘要附图']:
                sections['title'] = title
    
    # 分段提取
    full_text = md_content
    
    # 提取权利要求书
    claims_match = re.search(r'# 权 利 要 求 书\n(.*?)(?=\n# |\Z)', full_text, re.DOTALL)
    if claims_match:
        claims_text = claims_match.group(1)
        claim_items = re.findall(r'^(\d+)\. (.+?)(?=\n\d+\. |\Z)', claims_text, re.MULTILINE | re.DOTALL)
        sections['claims'] = [(num, text.strip()) for num, text in claim_items]
    
    # 提取说明书各章节
    tf_match = re.search(r'### 技术领域\n(.*?)(?=\n### |\Z)', full_text, re.DOTALL)
    if tf_match:
        sections['technical_field'] = tf_match.group(1).strip()
    
    bg_match = re.search(r'### 背景技术\n(.*?)(?=\n### |\Z)', full_text, re.DOTALL)
    if bg_match:
        sections['background'] = bg_match.group(1).strip()
    
    ic_match = re.search(r'### 发明内容\n(.*?)(?=\n### |\Z)', full_text, re.DOTALL)
    if ic_match:
        sections['invention_content'] = ic_match.group(1).strip()
    
    dd_match = re.search(r'### 附图说明\n(.*?)(?=\n### |\Z)', full_text, re.DOTALL)
    if dd_match:
        sections['description_of_drawings'] = dd_match.group(1).strip()
    
    em_match = re.search(r'### 具体实施方式\n(.*?)(?=\n### |\n# |\Z)', full_text, re.DOTALL)
    if em_match:
        sections['detailed_description'] = em_match.group(1).strip()
    
    # 提取摘要
    abstract_match = re.search(r'# 摘 要\n(.*?)(?=\n# |\Z)', full_text, re.DOTALL)
    if abstract_match:
        abstract_text = abstract_match.group(1).strip()
        # 移除段落编号
        abstract_text = re.sub(r'^\[\d{4}\] ', '', abstract_text, flags=re.MULTILINE)
        sections['abstract'] = abstract_text
    
    return sections


def clean_text(text: str) -> str:
    """清理文本，移除Markdown格式标记"""
    # 移除粗体/斜体
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'\*(.+?)\*', r'\1', text)
    # 保留段落编号
    return text.strip()


def build_xml(sections: dict) -> str:
    """构建ST.36格式的XML"""
    
    # 根元素
    root = ET.Element('patent-document')
    root.set('xmlns', 'http://www.wipo.int/standards/st36/ns')
    root.set('dtd-version', '2.0')
    root.set('file', f"{sections['title']}.xml")
    root.set('status', 'new')
    root.set('doc-number', '')
    root.set('date-produced', datetime.now().strftime('%Y%m%d'))
    root.set('lang', 'zh')
    
    # 文件首部
    subdoc_info = ET.SubElement(root, 'subdoc-bibliographic-information')
    
    # 发明名称
    invention_title = ET.SubElement(subdoc_info, 'invention-title')
    invention_title.set('id', 'aa')
    invention_title.text = sections['title']
    
    # 申请人信息（占位）
    inventors = ET.SubElement(subdoc_info, 'inventors')
    ET.SubElement(inventors, 'first-named-inventor')
    
    # 分类号（占位）
    class_elem = ET.SubElement(subdoc_info, 'classification-ipc')
    ET.SubElement(class_elem, 'classification-ipc-primary')
    
    # 摘要
    abstract_doc = ET.SubElement(root, 'subdoc-abstract')
    if sections['abstract']:
        p = ET.SubElement(abstract_doc, 'paragraph')
        p.set('id', 'P-00001')
        p.text = clean_text(sections['abstract'])
    
    # 权利要求书
    claims_doc = ET.SubElement(root, 'subdoc-claims')
    for num, claim_text in sections['claims']:
        claim_elem = ET.SubElement(claims_doc, 'claim')
        claim_elem.set('id', f'CLM-{int(num):05d}')
        claim_elem.set('num', num)
        
        # 判断是否为从权
        dep_match = re.match(r'根据权利要求(\d+(?:或\d+)*)', claim_text)
        if dep_match:
            claim_elem.set('claim-type', 'dependent')
            dep_ref = ET.SubElement(claim_elem, 'claim-reference')
            dep_ref.set('depends_on', f'CLM-{int(dep_match.group(1)):05d}')
        else:
            claim_elem.set('claim-type', 'independent')
        
        claim_text_elem = ET.SubElement(claim_elem, 'claim-text')
        claim_text_elem.text = clean_text(claim_text)
    
    # 说明书
    spec_doc = ET.SubElement(root, 'subdoc-description')
    
    sections_map = [
        ('technical-field', '技术领域', sections['technical_field']),
        ('background-of-the-invention', '背景技术', sections['background']),
        ('summary-of-the-invention', '发明内容', sections['invention_content']),
        ('brief-description-of-drawings', '附图说明', sections['description_of_drawings']),
        ('detailed-description-of-the-invention', '具体实施方式', sections['detailed_description']),
    ]
    
    para_counter = 1
    
    for section_tag, section_title, section_content in sections_map:
        if not section_content:
            continue
        
        section_elem = ET.SubElement(spec_doc, section_tag)
        title_elem = ET.SubElement(section_elem, 'section-header')
        title_elem.text = section_title
        
        # 按段落编号分割
        paras = re.split(r'\n(?=\[\d{4}\])', section_content)
        for para in paras:
            para = para.strip()
            if not para:
                continue
            
            # 提取段落编号和内容
            para_match = re.match(r'\[(\d{4})\] (.+)', para, re.DOTALL)
            if para_match:
                para_elem = ET.SubElement(section_elem, 'paragraph')
                para_elem.set('id', f'P-{para_counter:05d}')
                para_elem.text = clean_text(para_match.group(2))
                para_counter += 1
            else:
                para_elem = ET.SubElement(section_elem, 'paragraph')
                para_elem.set('id', f'P-{para_counter:05d}')
                para_elem.text = clean_text(para)
                para_counter += 1
    
    # 格式化XML输出
    xml_str = ET.tostring(root, encoding='unicode', xml_declaration=False)
    dom = minidom.parseString(xml_str)
    pretty_xml = dom.toprettyxml(indent='  ', encoding='UTF-8').decode('utf-8')
    # 移除多余的XML声明行
    lines = pretty_xml.split('\n')
    pretty_xml = '<?xml version="1.0" encoding="UTF-8"?>\n' + '\n'.join(lines[1:])
    
    return pretty_xml


def convert_patent_md_to_xml(md_path: str, xml_path: str = None) -> str:
    """主函数：将Markdown专利文件转换为XML"""
    if not os.path.exists(md_path):
        print(f"错误：找不到文件 {md_path}")
        sys.exit(1)
    
    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if xml_path is None:
        xml_path = os.path.splitext(md_path)[0] + '.xml'
    
    sections = extract_sections(content)
    xml_content = build_xml(sections)
    
    with open(xml_path, 'w', encoding='utf-8') as f:
        f.write(xml_content)
    
    print(f"✅ XML数据包已生成：{xml_path}")
    print(f"   - 发明名称：{sections['title']}")
    print(f"   - 权利要求项数：{len(sections['claims'])} 项")
    return xml_path


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python generate_xml.py <input.md> [output.xml]")
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    convert_patent_md_to_xml(input_path, output_path)
