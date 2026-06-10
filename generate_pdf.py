import os
import re
import markdown
from fpdf import FPDF, XPos, YPos

class ManualBookPDF(FPDF):
    def header(self):
        self.set_font('helvetica', 'I', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, 'NetByte Wifi - Manual Book Outline & Rancangan', border=0, align='L', new_x=XPos.RIGHT, new_y=YPos.TOP)
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('helvetica', 'I', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f'Halaman {self.page_no()}/{{nb}}', border=0, align='C')

def clean_text_for_latin1(text):
    emoji_replacements = {
        '📌': '[OUTLINE]',
        '📖': '[BAB]',
        '🛠️': '[TOOLS]',
        '💡': '[INFO]',
        '⚠️': '[PERINGATAN]',
        '⚡': '[CEPAT]',
        '✅': '[OK]',
        '💡 ': 'INFO: ',
        '⚠️ ': 'PERINGATAN: ',
    }
    
    for emoji, replacement in emoji_replacements.items():
        text = text.replace(emoji, replacement)
        
    cleaned_chars = []
    for char in text:
        try:
            char.encode('latin-1')
            cleaned_chars.append(char)
        except UnicodeEncodeError:
            cleaned_chars.append(' ')
    return "".join(cleaned_chars)

def replace_tables_with_lists(text):
    lines = text.split('\n')
    new_lines = []
    in_table = False
    headers = []
    
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('|') and stripped.endswith('|'):
            parts = [p.strip() for p in stripped.split('|')[1:-1]]
            
            # Abaikan baris separator seperti |:---|:---|
            if all(re.match(r'^:?-+:?$', p) for p in parts if p):
                continue
                
            if not in_table:
                headers = parts
                in_table = True
                new_lines.append("\n**Pemetaan Modul Aplikasi:**\n")
                continue
            
            # Baris data tabel
            row_items = []
            for i, part in enumerate(parts):
                header = headers[i] if i < len(headers) else f"Kolom {i+1}"
                row_items.append(f"**{header}**: {part}")
            new_lines.append("* " + " - ".join(row_items))
        else:
            if in_table:
                in_table = False
                headers = []
            new_lines.append(line)
            
    return '\n'.join(new_lines)

def convert_md_to_pdf(md_path, pdf_path):
    print(f"Membaca file markdown: {md_path}")
    with open(md_path, 'r', encoding='utf-8') as f:
        md_content = f.read()

    # Pre-processing markdown content to make it compatible with fpdf2 write_html
    # 1. Hapus atau ubah diagram mermaid menjadi blockquote teks biasa agar tidak merusak tata letak
    mermaid_pattern = re.compile(r'```mermaid\s+([\s\S]*?)\s*```')
    def replace_mermaid(match):
        flow = match.group(1).strip()
        lines = flow.split('\n')
        steps = []
        for line in lines:
            if '-->' in line:
                parts = line.split('-->')
                for p in parts:
                    clean_p = re.sub(r'\[|\]|\(|\)|\{|\}', '', p).strip()
                    if clean_p and clean_p not in steps:
                        steps.append(clean_p)
        flow_str = " -> ".join(steps)
        return f"\n> **Alur Proses:** {flow_str}\n"

    md_content = mermaid_pattern.sub(replace_mermaid, md_content)

    # 2. Ganti link file:// agar lebih ramah dibaca di PDF (tampilkan nama file saja)
    file_link_pattern = re.compile(r'\[([^\]]+)\]\(file:///[^\)]+\)')
    md_content = file_link_pattern.sub(r'**\1**', md_content)

    # 3. Ganti tabel markdown dengan representasi list
    md_content = replace_tables_with_lists(md_content)

    # 4. Bersihkan emoji & karakter non-latin-1 sebelum konversi markdown
    md_content = clean_text_for_latin1(md_content)

    # 5. Konversi ke HTML menggunakan library markdown
    html_content = markdown.markdown(md_content, extensions=['fenced_code', 'nl2br'])

    # Ganti tag <strong> dengan <b>, <em> dengan <i>
    html_content = html_content.replace('<strong>', '<b>').replace('</strong>', '</b>')
    html_content = html_content.replace('<em>', '<i>').replace('</em>', '</i>')
    
    # Bungkus dalam struktur HTML dasar dengan font helvetica
    full_html = f"""
    <font face="helvetica" size="3">
    {html_content}
    </font>
    """

    print("Memulai pembuatan PDF...")
    pdf = ManualBookPDF()
    pdf.alias_nb_pages()
    pdf.set_margins(15, 20, 15)
    pdf.add_page()
    
    # Set font awal
    pdf.set_font("helvetica", size=10)
    
    # Tulis HTML ke PDF
    pdf.write_html(full_html)
    
    # Simpan file
    pdf.output(pdf_path)
    print(f"PDF berhasil dibuat dan disimpan di: {pdf_path}")

if __name__ == "__main__":
    workspace_dir = r"c:\Users\USER\.gemini\antigravity\scratch\billing wifi"
    md_file = r"C:\Users\USER\.gemini\antigravity\brain\79e83dea-e198-4b58-8a39-8a8c9d1178e6\manual_book_outline.md"
    pdf_output = os.path.join(workspace_dir, "Manual_Book_Outline_NetByte_Wifi.pdf")
    
    convert_md_to_pdf(md_file, pdf_output)
