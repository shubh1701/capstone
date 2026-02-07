import os, json, datetime
from fpdf import FPDF

def aggregate_and_save(semgrep_json, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, 'report.json'), 'w') as f:
        json.dump(semgrep_json, f, indent=2)
    seen = {}
    for res in semgrep_json.get('results', []):
        extra = res.get('extra', {})
        path = extra.get('path', res.get('path', 'unknown'))
        start = None
        if isinstance(extra.get('start'), dict):
            start = extra['start'].get('line')
        message = extra.get('message', res.get('check_id', 'Finding'))
        key = (path, start, message)
        if key not in seen:
            seen[key] = {'path': path, 'line': start, 'message': message, 'ai': res.get('ai_explanation', '')}
        elif len(res.get('ai_explanation','')) > len(seen[key]['ai']):
            seen[key]['ai'] = res['ai_explanation']
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font('Arial', 'B', 14)
    pdf.cell(0, 10, 'Secure Code Reviewer Report', ln=True)
    pdf.set_font('Arial', '', 10)
    pdf.cell(0, 8, f'Date: {datetime.datetime.now()}', ln=True)
    pdf.ln(5)
    for i, e in enumerate(seen.values(), 1):
        pdf.set_font('Arial', 'B', 11)
        pdf.multi_cell(0, 6, f"{i}. {e['message']}")
        pdf.set_font('Arial', '', 10)
        pdf.multi_cell(0, 6, f"File: {e['path']}  |  Line: {e['line']}")
        pdf.multi_cell(0, 6, f"{e['ai']}\n")
        pdf.ln(2)
    out_pdf = os.path.join(out_dir, 'report.pdf')
    pdf.output(out_pdf)
    print(f"✅ Clean PDF generated: {out_pdf}")
