# tools.py
from agents import function_tool
import pypdf
from typing import List
import os

def _parse_pdf_impl(path: str) -> str:
    reader = pypdf.PdfReader(path)
    return "\n".join(p.extract_text() or "" for p in reader.pages)

@function_tool
def parse_pdf(path: str) -> str:
    return _parse_pdf_impl(path=path)


def _split_sections_impl(text: str) -> List[str]:
    return [section.strip() for section in text.split("\n\n") if section.strip()]

@function_tool
def split_sections(text: str) -> List[str]:
    return _split_sections_impl(text=text)



def _smart_write_md_impl(text: str, custom_path: str = "") -> str:
    try:
        # Determine output path
        if custom_path and custom_path.strip():
            out_path = custom_path.strip()
        else:
            out_path = "improved.md"
        
        # Ensure the directory exists
        directory = os.path.dirname(out_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
        
        # Write the file with proper error handling
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(text.rstrip() + "\n")
        
        # Verify the file was written successfully
        if os.path.exists(out_path) and os.path.getsize(out_path) > 0:
            return f"Successfully saved to: {os.path.abspath(out_path)}"
        else:
            return f"Error: File was not written successfully to {os.path.abspath(out_path)}"
            
    except Exception as e:
        return f"Error writing file: {str(e)}"

def smart_write_md(text: str, custom_path: str = "") -> str:
    return _smart_write_md_impl(text=text, custom_path=custom_path)
