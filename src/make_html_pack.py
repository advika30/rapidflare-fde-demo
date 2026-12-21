"""Create a portable Sales brief with an embedded workbook and local run guide."""
import base64
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def format_inline(text):
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return text


def render_table(rows):
    rows = [r for r in rows if not all(re.fullmatch(r":?-+:?", c) for c in r)]
    head = "<tr>" + "".join("<th>" + format_inline(c) + "</th>" for c in rows[0]) + "</tr>"
    body = "".join("<tr>" + "".join("<td>" + format_inline(c) + "</td>" for c in r) + "</tr>" for r in rows[1:])
    return "<table><thead>" + head + "</thead><tbody>" + body + "</tbody></table>"


def render_sections(markdown):
    result = []
    for section in markdown.split("<!-- pagebreak -->"):
        lines = section.strip().splitlines()
        out = []
        in_list = False
        table = []
        for line in lines:
            line = line.strip()
            if line.startswith("|"):
                if in_list:
                    out.append("</ul>")
                    in_list = False
                table.append([cell.strip() for cell in line.strip("|").split("|")])
                continue
            if table:
                out.append(render_table(table))
                table = []
            if not line:
                continue
            if line.startswith("- "):
                if not in_list:
                    out.append("<ul>")
                    in_list = True
                out.append("<li>" + format_inline(line[2:]) + "</li>")
                continue
            if in_list:
                out.append("</ul>")
                in_list = False
            if line.startswith("### "):
                out.append("<h3>" + format_inline(line[4:]) + "</h3>")
            elif line.startswith("# "):
                out.append("<h2>" + format_inline(line[2:]) + "</h2>")
            elif line.startswith("> "):
                out.append("<aside>" + format_inline(line[2:]) + "</aside>")
            else:
                out.append("<p>" + format_inline(line) + "</p>")
        if table:
            out.append(render_table(table))
        if in_list:
            out.append("</ul>")
        result.append("<section>" + "\n".join(out) + "</section>")
    return "\n".join(result)


def make_html_pack():
    md = (ROOT / "docs/demo_pack.md").read_text()
    # The cover's navigation is rendered separately, with no network dependency.
    sections = render_sections("<!-- pagebreak -->".join(md.split("<!-- pagebreak -->")[1:]))
    workbook = base64.b64encode((ROOT / "catalog/catalog.xlsx").read_bytes()).decode()
    readme = base64.b64encode((ROOT / "README.md").read_bytes()).decode()
    guide = """
    <section id="run-guide"><h2>Run guide</h2>
    <p>Use Python 3.10 or later. From the repository root, install the dependencies and try the local reference advisor.</p>
    <pre>python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/agent.py "What is the AIB-MN33-S1 operating temperature?"</pre>
    <h3>Rebuild the catalog</h3>
    <p>Put the original supplier PDFs in one folder and replace the example path.</p>
    <pre>python src/ingest.py --input /path/to/datasheets --output catalog/catalog.xlsx
DATASHEETS=/path/to/datasheets python -m unittest discover -s tests -v</pre>
    <h3>Use the interactive advisor</h3>
    <p>Create a ChatGPT Project, upload the workbook and paste the instructions from docs/chatgpt_project_instructions.md. Check cited pages in Provenance. ChatGPT access and usage limits apply.</p>
    <p><a download="README.md" href="data:text/markdown;base64,README_DATA">Download the full README</a></p></section>
    """.replace("README_DATA", readme)
    page = """<!doctype html><html lang="en"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>NVIDIA Marketplace Sales Demo Pack</title>
    <style>
    *{box-sizing:border-box}body{margin:0;background:#eef4f5;color:#263d50;font:16px/1.6 system-ui,sans-serif}
    header{background:#142d43;color:white;padding:36px max(5vw,24px)}header p{max-width:760px}
    main{max-width:900px;margin:auto;padding:20px}section{background:white;border-radius:12px;padding:24px;margin:18px 0}
    h1,h2,h3{line-height:1.2}h2{color:#142d43}h3{color:#087e78}a{color:#087e78}
    nav{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin:20px 0}
    .button{background:#087e78;color:white;padding:12px 18px;border-radius:7px;text-decoration:none;font-weight:700}
    .secondary{background:white;color:#087e78;border:1px solid #087e78}
    aside,pre{background:#eaf5f3;padding:14px;border-radius:7px;overflow:auto}pre{white-space:pre-wrap}
    table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:8px;border-bottom:1px solid #d9e5e9}th{background:#eaf5f3}
    @media print{section{break-before:page}body{background:white}}
    </style></head><body><header><small>RAPIDFLARE / SALES BRIEF</small>
    <h1>NVIDIA Marketplace</h1><p>Prepare for the customer call with documented product specifications and clear follow-up questions.</p></header>
    <main><nav><a class="button" download="catalog.xlsx" href="data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,WORKBOOK_DATA">Download Excel catalog (.xlsx)</a>
    <a class="button secondary" href="#run-guide">Read the run guide</a></nav>
    <section><h2>How the workflow works</h2><p>Supplier PDFs provide the evidence. Python extracts and checks the values, then writes the catalog and source pages to Excel. The GPT advisor uses that workbook to answer questions and flag gaps.</p>
    <h3>Workbook format</h3><p>Catalog holds product rows, Facts preserves source wording, and Provenance records the PDF and page for each populated value.</p></section>
    GUIDE
    SECTIONS
    </main></body></html>"""
    # The original Markdown cover includes online links. The portable cover above
    # supplies local navigation and an embedded workbook instead.
    page = page.replace("WORKBOOK_DATA", workbook).replace("SECTIONS", sections).replace("GUIDE", guide)
    page = "\n".join(line.rstrip() for line in page.splitlines()) + "\n"
    (ROOT / "docs/demo_pack.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    make_html_pack()
