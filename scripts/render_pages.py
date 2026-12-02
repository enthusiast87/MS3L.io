"""Render pages with python-liquid as a stand-in for Jekyll, for machines without Ruby.

    python -m pip install python-liquid pyyaml
    python scripts/render_pages.py . _site/replica index.md ko/index.md research.md ko/research.md

Writes one HTML file per page into the output folder (ko/research.md becomes
ko__research.html) using the real layout, includes and _data, so a template or
data change can be checked by diffing the output before and after. It is a
replica, not Jekyll: there is no kramdown pass (every page is already HTML),
`relative_url` is the identity, and `jekyll.environment` is "development".
Two differences from Jekyll's Liquid are papered over below - the include
parameter syntax, and python-liquid binding a variable named after the include
file inside it, which would shadow `members` in pages/members.html.
"""
import sys, os, re, json, datetime, glob
sys.stdout.reconfigure(encoding="utf-8")
import yaml
from liquid import Environment
try:
    from liquid import FileSystemLoader
except ImportError:
    from liquid.loaders import FileSystemLoader

ROOT, OUT = sys.argv[1], sys.argv[2]
SITE_URL = "https://ms3l.org"
def read(p): return open(p, "rb").read().decode("utf-8").replace("\r\n", "\n")

def jekyllify(src):
    # {% include name.html a=b c="d" %}  ->  {% include "name.html", inc_a: b, inc_c: "d" %}
    def fix(m):
        name, args = m.group(1), m.group(2)
        pairs = re.findall(r'(\w+)=("[^"]*"|\'[^\']*\'|\S+)', args)
        tail = "".join(f", inc_{k}: {v}" for k, v in pairs)
        # python-liquid binds a variable named after the file inside the include
        # (members.html -> members), which Jekyll's include tag never does; the
        # alias keeps that binding on a name no template uses.
        return '{% include "' + name + '" with inc_unused as inc_unused' + tail + ' %}'
    src = re.sub(r'{%-?\s*include\s+(\S+\.html)([^%]*?)-?%}', fix, src)
    src = re.sub(r'\binclude\.(\w+)', r'inc_\1', src)
    return src

inc_dir = os.path.join(OUT, "_inc")
for p in glob.glob(os.path.join(ROOT, "_includes", "**", "*.html"), recursive=True):
    rel = os.path.relpath(p, os.path.join(ROOT, "_includes")).replace("\\", "/")
    dst = os.path.join(inc_dir, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w", encoding="utf-8").write(jekyllify(read(p)))

data = {}
for p in glob.glob(os.path.join(ROOT, "_data", "*.yml")):
    data[os.path.splitext(os.path.basename(p))[0]] = yaml.safe_load(read(p))
config = yaml.safe_load(read(os.path.join(ROOT, "_config.yml")))
site = dict(config); site["data"] = data; site["url"] = SITE_URL
site["time"] = datetime.datetime.now()

env = Environment(loader=FileSystemLoader(inc_dir + "/"))
def relative_url(_c, v): return str(v)
def absolute_url(_c, v): return SITE_URL + str(v)
def jsonify(_c, v): return json.dumps(v, ensure_ascii=False)
def date(_c, v, fmt):
    if v is None or not hasattr(v, "strftime") and not isinstance(v, str): return ""
    if isinstance(v, str): v = datetime.date.fromisoformat(v[:10])
    if fmt == "%s":
        if isinstance(v, datetime.date) and not isinstance(v, datetime.datetime):
            v = datetime.datetime(v.year, v.month, v.day)
        return str(int(v.timestamp()))
    return v.strftime(fmt.replace("%-d", "%#d").replace("%-m", "%#m"))
def where_exp(_c, arr, var, expr):
    m = re.match(rf"{var}\.(\w+)\s+contains\s+'([^']*)'", expr)
    if not m: raise ValueError(expr)
    return [x for x in arr if m.group(2) in str(x.get(m.group(1), ""))]
for f in (relative_url, absolute_url, jsonify, date, where_exp): env.filters[f.__name__] = f

def page_url(md):
    name = os.path.splitext(md.replace("\\", "/"))[0]
    if name == "index": return "/"
    if name.endswith("/index"): return "/" + name[:-len("index")]
    return f"/{name}.html"

def render_page(md):
    text = read(os.path.join(ROOT, md))
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    fm = yaml.safe_load(m.group(1)); body = text[m.end():]
    page = dict(fm); page["url"] = page_url(md)
    ctx = {"site": site, "page": page, "jekyll": {"environment": "development"}}
    content = env.parse(jekyllify(body)).render(ctx)
    layout = env.parse(jekyllify(read(os.path.join(ROOT, "_layouts", "default.html"))))
    return layout.render({**ctx, "content": content})

for md in sys.argv[3:]:
    out = os.path.join(OUT, os.path.splitext(md)[0].replace("\\", "/").replace("/", "__") + ".html")
    html = render_page(md)
    open(out, "w", encoding="utf-8").write(html)
    print(out, len(html), "bytes")
