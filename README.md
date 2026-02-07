Secure Code Reviewer CLI — Full (Semgrep + Local Transformers AI, PDF report)

Quick steps:
1. source ~/Downloads/secure_code_reviewer_final_rebuild/venv/bin/activate
2. export LOCAL_MODEL_NAME=~/Downloads/secure_code_reviewer_final_rebuild/phi3_model
3. pip install semgrep transformers torch fpdf
4. python3 main.py --target vulnerable_samples --rules semgrep_rules/owasp_top10 --out reports
5. open reports/report.pdf
