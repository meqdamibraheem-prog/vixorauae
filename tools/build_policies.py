"""Rebuild the store's policies (in-app page in store/index.html + static /store/policies/) from tools/policies_text.py."""
import html, json, os, sys
os.chdir(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, "tools")
from policies_text import SECTIONS

D = json.load(open("store/products.json", encoding="utf-8"))
vat = D["vat"]
del_inc = f"{round(D['delivery'] * (1 + vat)):,}"
free_inc = f"{round(D['free_over'] * (1 + vat)):,}"
ins_inc = f"{round(D.get('install', 0) * (1 + vat)):,}"
f = lambda t: t.format(del_inc=del_inc, free_inc=free_inc, ins_inc=ins_inc)


def js(t):
    return (t.replace("'", "\\'").replace("{del_inc}", "'+fmt(inc(D.delivery))+'")
            .replace("{free_inc}", "'+fmt(inc(D.free_over))+'").replace("{ins_inc}", "'+fmt(inc(D.install||0))+'"))


body = "".join(f"\n  <h2>${{T('{js(a)}','{js(b)}')}}</h2><ul>"
               + "".join(f"<li>${{T('{js(x)}','{js(y)}')}}</li>" for x, y in items) + "</ul>"
               for a, b, items in SECTIONS)
p = "store/index.html"
s = open(p, encoding="utf-8").read()
start, end = s.index("function policies(){"), s.index("function paidView(")
s = (s[:start] + "function policies(){\n  nav('');return `<div class=\"wrap pol\"><h1>${T('الشروط والسياسات','Terms & policies')}</h1>"
     + body + "\n</div>`;\n}\n" + s[end:])
open(p, "w", encoding="utf-8").write(s)

e = html.escape
ar = "".join(f"<h2>{e(a)}</h2><ul>" + "".join(f"<li>{e(f(x))}</li>" for x, y in it) + "</ul>" for a, b, it in SECTIONS)
en = "".join(f"<h2>{e(b)}</h2><ul>" + "".join(f"<li>{e(f(y))}</li>" for x, y in it) + "</ul>" for a, b, it in SECTIONS)
sp = "store/policies/index.html"
t = open(sp, encoding="utf-8").read()
head = t[:t.index("<h1>الشروط والسياسات</h1>")]
open(sp, "w", encoding="utf-8").write(head + "<h1>الشروط والسياسات</h1>\n" + ar
                                      + '\n<div class="en" lang="en"><h1>Terms &amp; policies</h1>\n' + en
                                      + "</div>\n</div></div></body></html>\n")
print("policies rebuilt:", del_inc, free_inc)
