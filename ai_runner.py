import os, textwrap, sys
MODEL_NAME_ENV = os.environ.get('LOCAL_MODEL_NAME', './phi3_model')
MAX_TOKENS = int(os.environ.get('MAX_NEW_TOKENS', '80'))

def model_available():
    try:
        from transformers import AutoTokenizer
        AutoTokenizer.from_pretrained(MODEL_NAME_ENV, local_files_only=True)
        return True
    except Exception:
        return False

def explain_finding(finding, snippet):
    if not model_available():
        return heuristic_explain(finding, snippet)
    print(f"⚙️  Generating AI explanation for: {finding.get('extra', {}).get('message', '')}", flush=True)
    try:
        from transformers import AutoTokenizer, AutoModelForCausalLM
        import torch
        try:
            model = AutoModelForCausalLM.from_pretrained(
                MODEL_NAME_ENV, local_files_only=True,
                device_map='auto', low_cpu_mem_usage=True
            )
            tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME_ENV, local_files_only=True)
            print("✅ Model loaded with device_map='auto'", flush=True)
        except Exception as e_map:
            print("⚠️ Fallback to manual device load:", e_map, flush=True)
            tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME_ENV, local_files_only=True)
            model = AutoModelForCausalLM.from_pretrained(MODEL_NAME_ENV, local_files_only=True)
            device = "mps" if (hasattr(torch.backends, "mps") and torch.backends.mps.is_available()) else "cpu"
            model.to(device)
            print(f"✅ Model loaded to {device}", flush=True)
        prompt = build_prompt(finding, snippet)
        inputs = tokenizer(prompt, return_tensors="pt")
        try:
            device = next(model.parameters()).device
            inputs = {k: v.to(device) for k, v in inputs.items()}
        except Exception:
            pass
        with torch.no_grad():
            out_ids = model.generate(**inputs, max_new_tokens=MAX_TOKENS, do_sample=False)
        text = tokenizer.decode(out_ids[0], skip_special_tokens=True)
        print("✅ Explanation generated", flush=True)
        return text.strip()[:4000]
    except Exception as e:
        print("❌ MODEL ERROR:", e, file=sys.stderr, flush=True)
        return "[MODEL ERROR] " + str(e) + "\n" + heuristic_explain(finding, snippet)

def build_prompt(finding, snippet):
    msg = finding.get('extra', {}).get('message', '')
    file = finding.get('extra', {}).get('path', 'unknown')
    line = None
    if isinstance(finding.get('extra', {}).get('start'), dict):
        line = finding.get('extra', {}).get('start', {}).get('line')
    return textwrap.dedent(f"""
        You are a security expert. Explain the following finding clearly and briefly.

        File: {file}
        Line: {line}
        Message: {msg}

        Code:
        {snippet}

        Format:
        SEVERITY: <Low|Medium|High>
        EXPLANATION: <1 short paragraph>
        REMEDIATION: <one-line fix>
    """)

def heuristic_explain(finding, snippet):
    msg = finding.get('extra', {}).get('message', '')
    sev, exp, rem = "Medium", msg, "Fix according to secure coding practices."
    if 'sql' in msg.lower() or 'execute' in snippet:
        sev, exp, rem = "High", "Possible SQL injection due to string concatenation.", "Use parameterized queries or ORM."
    elif 'secret' in msg.lower() or 'API_KEY' in snippet:
        sev, exp, rem = "Medium", "Hardcoded secret detected.", "Move secrets to environment variables or secret manager."
    elif 'eval' in msg.lower():
        sev, exp, rem = "High", "Use of eval may lead to code injection or XSS.", "Avoid eval; sanitize input or use safer parser."
    return f"SEVERITY: {sev}\nEXPLANATION: {exp}\nREMEDIATION: {rem}"
