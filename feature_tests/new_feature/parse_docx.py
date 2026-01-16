"""
Parse docx file to get complete structure of titles and images in order.
"""
import zipfile
import xml.etree.ElementTree as ET
import os
import shutil
import json

DOCX_PATH = "feature_tests/new_feature/Décomposition du concept.docx"
OUTPUT_JSON = "feature_tests/new_feature/structure.json"

def extract_docx_structure():
    # First extract all images from docx
    extract_dir = os.path.join(os.path.dirname(DOCX_PATH), "extracted_content")
    if os.path.exists(extract_dir):
        shutil.rmtree(extract_dir)
    
    with zipfile.ZipFile(DOCX_PATH, 'r') as docx:
        docx.extractall(extract_dir)
        
        # Parse Relationships
        rels_xml = docx.read('word/_rels/document.xml.rels')
        rels_root = ET.fromstring(rels_xml)
        ns_rel = {'rel': 'http://schemas.openxmlformats.org/package/2006/relationships'}
        
        rid_map = {}
        for rel in rels_root.findall('rel:Relationship', ns_rel):
            rid = rel.get('Id')
            target = rel.get('Target')
            rid_map[rid] = target

        # Parse Document
        doc_xml = docx.read('word/document.xml')
        doc_root = ET.fromstring(doc_xml)
        
        namespaces = {
            'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
            'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
            'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
        }

        structure = []
        
        for p in doc_root.findall('.//w:p', namespaces):
            # Get text
            text_parts = []
            for t in p.findall('.//w:t', namespaces):
                if t.text:
                    text_parts.append(t.text)
            text = "".join(text_parts).strip()
            
            # Get images
            images = []
            for blip in p.findall('.//a:blip', namespaces):
                rid = blip.get(f"{{{namespaces['r']}}}embed")
                if rid and rid in rid_map:
                    target = rid_map[rid]
                    filename = os.path.basename(target)
                    images.append(filename)
            
            if text or images:
                structure.append({
                    "text": text,
                    "images": images
                })
        
        return structure

def main():
    print("Parsing document structure...\n")
    structure = extract_docx_structure()
    
    # Print structure
    print("=" * 60)
    print("DOCUMENT STRUCTURE (in order)")
    print("=" * 60)
    
    for i, item in enumerate(structure):
        if item["text"]:
            print(f"\n[{i}] TEXT: {item['text']}")
        if item["images"]:
            for img in item["images"]:
                print(f"    └── IMAGE: {img}")
    
    # Save to JSON
    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(structure, f, ensure_ascii=False, indent=2)
    
    print(f"\n\nStructure saved to {OUTPUT_JSON}")

if __name__ == "__main__":
    main()
