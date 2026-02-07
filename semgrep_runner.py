import subprocess, json, shlex
def run_semgrep(target, rules):
    try:
        cmd = f"semgrep --config {shlex.quote(rules)} --json {shlex.quote(target)}"
        out = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=300)
        return json.loads(out.stdout or out.stderr or '{}')
    except Exception as e:
        print("Semgrep error:", e)
        return {"results":[]}
