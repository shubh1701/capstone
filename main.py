#!/usr/bin/env python3
import argparse, os, json
from semgrep_runner import run_semgrep
from ai_runner import explain_finding, model_available
from aggregator import aggregate_and_save

def extract_snippet(finding):
    try:
        extra = finding.get('extra', {})
        return extra.get('lines') or extra.get('match') or ''
    except: return ''

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--target', required=True)
    parser.add_argument('--rules', required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)
    results = run_semgrep(args.target, args.rules)
    for f in results.get('results', []):
        snippet = extract_snippet(f)
        f['ai_explanation'] = explain_finding(f, snippet)
    aggregate_and_save(results, args.out)
    print("✅ Scan complete! Report saved to", args.out)
    print("AI Model:", "Local" if model_available() else "Heuristic only")
if __name__ == '__main__': main()
