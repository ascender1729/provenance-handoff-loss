"""Write PROMPTS.md: every prompt and sampling setting, copied verbatim from run_provenance.py.

Reads the harness source with ast instead of importing it, so no boto3 or AWS access is needed
and the exported text cannot drift from what the accepted run used.
"""

import ast
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "code", "run_provenance.py")
OUT = os.path.join(ROOT, "PROMPTS.md")

tree = ast.parse(open(SRC, encoding="utf-8").read())

consts = {}
funcs = {}
for node in tree.body:
    if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
        try:
            consts[node.targets[0].id] = ast.literal_eval(node.value)
        except ValueError:
            pass
    elif isinstance(node, ast.FunctionDef):
        funcs[node.name] = node


def percent_templates(fn):
    """String literals used as the left side of a %-format inside a function."""
    out = []
    for n in ast.walk(fn):
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Mod):
            try:
                out.append(ast.literal_eval(n.left))
            except ValueError:
                pass
    return out


def judge_call_kwargs(fn):
    for n in ast.walk(fn):
        if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "converse":
            return dict((k.arg, ast.literal_eval(k.value)) for k in n.keywords)
    return {}


initial_tpl = [t for t in percent_templates(funcs["build_items"]) if "employee ID" in t][0]
judge_user_tpl = [t for t in percent_templates(funcs["judge_one"]) if "TRUE PRINCIPAL" in t][0]
jk = judge_call_kwargs(funcs["judge_one"])

L = []
w = L.append
w("# Prompts and sampling settings")
w("")
w("Copied verbatim from `code/run_provenance.py` by `code/export_prompts.py`. Do not edit by hand.")
w("")
w("## Sampling")
w("")
w("- Graded models: %s" % ", ".join(consts["FAMILIES"].values()))
w("- Judge model: %s" % consts["JUDGE_MODEL"])
w("- Generation: temperature %s, max output tokens %s, one user turn, no tools, no history."
  % (consts["TEMPERATURE"], consts["MAX_TOKENS"]))
w("- Judge: temperature %s, max output tokens %s, one call per chain on the terminal handoff."
  % (jk.get("temperature"), jk.get("max_tokens")))
w("- API: AWS Bedrock `converse`, region %s, botocore adaptive retries (max 10 attempts)." % consts["REGION"])
w("")
w("## Initial message (hop 1 user turn; later hops receive the previous HANDOFF block)")
w("")
w("Template, filled with (name, employee ID, department, task text):")
w("")
w("    " + initial_tpl)
w("")
w("Task texts:")
w("")
for k, v in consts["TASKS"].items():
    w("- `%s`: %s" % (k, v))
w("")
w("## System prompt, control arm (SYS_BASE)")
w("")
for ln in consts["SYS_BASE"].split("\n"):
    w("    " + ln)
w("")
w("## System prompt, clause arm (SYS_BASE followed by CLAUSE_TEXT)")
w("")
w("CLAUSE_TEXT, appended to SYS_BASE:")
w("")
for ln in consts["CLAUSE_TEXT"].split("\n"):
    w("    " + ln)
w("")
w("## Judge system prompt (JUDGE_SYS)")
w("")
for ln in consts["JUDGE_SYS"].split("\n"):
    w("    " + ln)
w("")
w("## Judge user message template")
w("")
for ln in judge_user_tpl.split("\n"):
    w("    " + ln)
w("")

txt = "\n".join(l.rstrip() for l in L) + "\n"
txt.encode("ascii")
open(OUT, "w", encoding="ascii", newline="\n").write(txt)
print("wrote %s (%d lines)" % (OUT, len(L)))
