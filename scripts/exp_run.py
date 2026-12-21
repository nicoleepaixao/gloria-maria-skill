import sys, subprocess
from pypdf import PdfReader, PdfWriter, Transformation
script, out = sys.argv[1], sys.argv[2]
s = open(script).read()
def run(mode, off, path):
    code = s.replace('exec(open("/home/claude/gen4.py").read())', f'GEN4_MODE = "{mode}"; GEN4_OFF = {off}\nexec(open("/home/claude/gen4.py").read())')
    i = code.rindex("tot = build(T)"); code = code[:i] + f'T["out"] = "{path}"\n' + code[i:]
    open("/tmp/_run.py", "w").write(code); r = subprocess.run(["python3", "/tmp/_run.py"], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-3000:]); sys.exit(1)
    print(mode, r.stdout.strip().splitlines()[-1])
run("front", 0, "/tmp/_front.pdf")
fr = PdfReader("/tmp/_front.pdf"); nf = len(fr.pages) - 1   # last page is the end page
code = s.replace('exec(open("/home/claude/gen4.py").read())', 'exec(open("/home/claude/gen5.py").read())')
i = code.rindex("tot = build(T)"); code = code[:i] + f'tot = build_detail(T, "/tmp/_detail.pdf", {nf}, CHAPTERS)\nprint(tot)\n'
open("/tmp/_run5.py", "w").write(code); r = subprocess.run(["python3", "/tmp/_run5.py"], capture_output=True, text=True)
if r.returncode: print(r.stderr[-3000:]); sys.exit(1)
print("detail5", r.stdout.strip().splitlines()[-1])
dt = PdfReader("/tmp/_detail.pdf"); w = PdfWriter()
for p in fr.pages[:nf]: w.add_page(p)
k = 810.0 / 595.0
for p in dt.pages: w.add_page(p)
w.add_page(fr.pages[nf])
w.compress_identical_objects() if hasattr(w, "compress_identical_objects") else None
w.write(out); print("pages", len(w.pages))
