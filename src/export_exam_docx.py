"""Proje 12 çoktan seçmeli 5 seçenekli 10 sınav sorusunu Word (.docx) belgesine aktarır."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from docx import Document
from docx.shared import Pt, RGBColor

from src.config import TEAM_MEMBERS
from src.dashboard_helpers import EXAM_QUESTIONS


def main() -> None:
    doc = Document()

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(11)

    title = doc.add_heading("Proje 12: Büyük Ölçekli İş İlanları ve Beceri Analizi", level=0)
    title.runs[0].font.color.rgb = RGBColor(0x1D, 0x4E, 0xD8)

    subtitle = doc.add_paragraph()
    r_sub = subtitle.add_run("Çoktan Seçmeli 5 Seçenekli 10 Sınav Sorusu ve Cevap Anahtarı")
    r_sub.bold = True
    r_sub.font.size = Pt(13)

    meta = doc.add_paragraph()
    meta.add_run("Ders: ").bold = True
    meta.add_run("Büyük Veri Analitiği\n")
    meta.add_run("Araştırma Sorusu: ").bold = True
    meta.add_run("Hangi teknik yetkinliklerin talebi zaman içinde artıyor?\n")
    meta.add_run("Hazırlayan Ekip:\n").bold = True
    for m in TEAM_MEMBERS:
        meta.add_run(f"  • {m['student_no']} - {m['name']}\n")

    doc.add_heading("Sınav Soruları", level=1)

    for q in EXAM_QUESTIONS:
        p_q = doc.add_paragraph()
        p_q.paragraph_format.space_before = Pt(8)
        p_q.paragraph_format.space_after = Pt(3)
        run_num = p_q.add_run(f"Soru {q['id']}: ")
        run_num.bold = True
        run_num.font.color.rgb = RGBColor(0x1D, 0x4E, 0xD8)
        run_txt = p_q.add_run(q["question"])
        run_txt.bold = True

        for opt in q["options"]:
            p_opt = doc.add_paragraph(opt)
            p_opt.paragraph_format.left_indent = Pt(18)
            p_opt.paragraph_format.space_before = Pt(1)
            p_opt.paragraph_format.space_after = Pt(1)

    doc.add_page_break()
    doc.add_heading("Cevap Anahtarı ve Kısa Çözüm Açıklamaları", level=1)

    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    hdr[0].text = "Soru"
    hdr[1].text = "Doğru Cevap"
    hdr[2].text = "Kısa Teknik Açıklama"
    for cell in hdr:
        for run in cell.paragraphs[0].runs:
            run.bold = True

    for q in EXAM_QUESTIONS:
        row_cells = table.add_row().cells
        row_cells[0].text = f"Soru {q['id']}"
        row_cells[1].text = q["answer"]
        row_cells[2].text = q["explanation"]

    out_path = ROOT / "Teslim_Belgeleri" / "Proje12_10_Sinav_Sorusu.docx"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    print(f"[OK] Word sınav soruları belgesi oluşturuldu: {out_path}")


if __name__ == "__main__":
    main()
