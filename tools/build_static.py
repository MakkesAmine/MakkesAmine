"""Builds the static SVG assets of the profile README (run locally: python tools/build_static.py)."""
import os, re, random, html
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "assets")
os.makedirs(A, exist_ok=True)
FONT = "'JetBrains Mono','SF Mono',Consolas,Menlo,'DejaVu Sans Mono','Courier New',monospace"
RED, BG = "#e11d2e", "#050505"
random.seed(11)


def write(name, s):
    with open(os.path.join(A, name), "w", encoding="utf-8") as f:
        f.write(s)


def esc(t):
    return html.escape(t, quote=False)


def title(x, y, name, cmd):
    return (f'<rect x="{x}" y="{y-11}" width="11" height="11" fill="{RED}"/>'
            f'<text x="{x+22}" y="{y}" fill="#fff" font-size="17" font-weight="700">{name}</text>'
            f'<text x="{x+22+len(name)*10.5+14}" y="{y}" fill="#6b6b6b" font-size="13">{esc(cmd)}</text>')


def svg(w, h, body, extra=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family="{FONT}">{extra}<rect width="{w}" height="{h}" fill="{BG}"/>{body}</svg>')


# ------------------------------------------------------------------ header
GLYPH = {
 "A": ["01110","10001","10001","11111","10001","10001","10001"],
 "M": ["10001","11011","10101","10101","10001","10001","10001"],
 "I": ["11111","00100","00100","00100","00100","00100","11111"],
 "N": ["10001","11001","10101","10101","10011","10001","10001"],
 "E": ["11111","10000","10000","11110","10000","10000","11111"],
 "K": ["10001","10010","10100","11000","10100","10010","10001"],
 "S": ["01111","10000","10000","01110","00001","00001","11110"],
}


def pixel_text(word, x0, y0, c, gap=1):
    out, cx = [], x0
    for ch in word:
        g = GLYPH[ch]
        for r, row in enumerate(g):
            for k, b in enumerate(row):
                if b == "1":
                    shade = ["#ff3b4a", "#f02a3b", "#e11d2e", "#d0182a", "#bf1426", "#ae1122", "#9c0e1d"][r]
                    anim = ""
                    if random.random() < 0.12:
                        d = round(random.uniform(2, 5), 1)
                        anim = (f'<animate attributeName="opacity" values="1;.45;1" dur="{d}s" '
                                f'begin="{round(random.uniform(0,3),1)}s" repeatCount="indefinite"/>')
                    out.append(f'<rect x="{cx+k*c}" y="{y0+r*c}" width="{c-2}" height="{c-2}" fill="{shade}">{anim}</rect>')
        cx += (5 + gap) * c
    return "".join(out), cx


def header():
    W, H = 900, 300
    from PIL import ImageOps
    im = Image.open(os.path.join(ROOT, "tools", "avatar.jpg")).convert("L")
    im = im.crop((60, 16, 140, 96)).resize((40, 40), Image.LANCZOS)
    im = ImageOps.autocontrast(im, cutoff=3)
    cells, cs = [], 7
    px, py = 24, 10
    for gy in range(40):
        for gx in range(40):
            dx, dy = (gx - 19.5) / 19.5, (gy - 20) / 21
            mask = max(0.0, 1 - (dx * dx + dy * dy) ** 1.5)
            v = (im.getpixel((gx, gy)) / 255) ** 1.9 * mask
            if v < 0.1:
                continue
            lvl = min(1, v * 1.25)
            r = int(70 + 185 * lvl); g = int(6 + 28 * lvl * lvl); b = int(14 + 30 * lvl * lvl)
            anim = ""
            if random.random() < 0.16:
                anim = (f'<animate attributeName="opacity" values="1;.35;1" dur="{round(random.uniform(1.8,4.8),1)}s" '
                        f'begin="{round(random.uniform(0,3),1)}s" repeatCount="indefinite"/>')
            cells.append(f'<rect x="{px+gx*cs}" y="{py+gy*cs}" width="{cs-1}" height="{cs-1}" fill="rgb({r},{g},{b})">{anim}</rect>')
    c = 12
    l1, _ = pixel_text("AMINE", 330, 34, c)
    l2, _ = pixel_text("MAKKES", 330, 34 + 7 * c + 14, c)
    body = (
        f'<rect x="14" y="14" width="{W-28}" height="{H-28}" fill="none" stroke="#1c1c1c"/>'
        + "".join(cells) + l1 + l2 +
        f'<text x="330" y="262" fill="#e8e8e8" font-size="16" font-weight="700">IT Engineer · Full Stack Developer · Data Scientist</text>'
        f'<rect x="330" y="275" width="8" height="8" fill="{RED}"/>'
        f'<text x="346" y="283" fill="#8a8a8a" font-size="13">Tunis, Tunisia · AI · ML · MLOps · Big Data</text>'
        f'<rect x="{W-48}" y="262" width="10" height="20" fill="{RED}"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1.1s" repeatCount="indefinite"/></rect>'
    )
    write("header.svg", svg(W, H, body))


# ------------------------------------------------------------------ about
LOG = [
    ("a1f3c92", "HEAD -> main", "launched GetHired: now open source, come take a look"),
    ("b72e5d0", "", "graduated: IT Engineer, ESPRIT"),
    ("8d41c6a", "", "built NovaMedica: medical chatbot + OCR + drug recommendation"),
    ("7be40d1", "", "shipped a Data Analyst Agent in Python"),
    ("3c9d8e5", "", "went deep on MLOps: pipelines, CI/CD, reproducible ML"),
    ("0000000", "", "init: curious about data, Tunis"),
]


def about():
    W, step = 900, 34
    H = 70 + step * len(LOG) + 20
    b = [title(24, 34, "about", "git log --graph"),
         f'<rect x="24" y="56" width="{W-48}" height="{step*len(LOG)+8}" fill="#0a0a0a" stroke="#1a1a1a"/>']
    x = 46
    y0 = 56 + 26
    b.append(f'<line x1="{x}" y1="{y0}" x2="{x}" y2="{y0+step*(len(LOG)-1)}" stroke="#7a1019" stroke-width="2"/>')
    for i, (h, ref, msg) in enumerate(LOG):
        y = y0 + i * step
        fill = RED if i else "none"
        b.append(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{fill}" stroke="{RED}" stroke-width="2">'
                 f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;{i/8:.2f};1" dur="1.2s" fill="freeze" begin="0s"/></circle>')
        tx = 68
        b.append(f'<text x="{tx}" y="{y+4}" fill="{RED}" font-size="13" font-weight="700">{h}</text>')
        tx += 70
        if ref:
            b.append(f'<text x="{tx}" y="{y+4}" fill="#ff5a66" font-size="13" font-weight="700">({ref})</text>')
            tx += (len(ref) + 3) * 7.9 + 8
        b.append(f'<text x="{tx:.0f}" y="{y+4}" fill="#d6d6d6" font-size="13">{esc(msg)}</text>')
    write("about.svg", svg(W, H, "".join(b)))


# ------------------------------------------------------------------ stack
BRAND = {
 "python": "4B8BBE", "openjdk": "E76F00", "csharp": "A179DC", "cplusplus": "3A8FD9", "c": "A8B9CC",
 "rust": "F74C00", "php": "777BB4", "javascript": "F7DF1E", "typescript": "3178C6", "gnubash": "E5E5E5",
 "react": "61DAFB", "angular": "DD0031", "nextdotjs": "FFFFFF", "nestjs": "E0234E", "threedotjs": "FFFFFF",
 "laravel": "FF2D20", "springboot": "6DB33F", "django": "44B78B", "fastapi": "00B8A9", "flask": "FFFFFF",
 "dotnet": "8A6CFF", "pytorch": "EE4C2C", "tensorflow": "FF6F00", "scikitlearn": "F7931E", "jupyter": "F37626",
 "pandas": "E70488", "openai": "FFFFFF", "claude": "D97757", "huggingface": "FFD21E", "langchain": "3DD6C3",
 "langgraph": "3DD6C3", "crewai": "FF5A50", "ollama": "FFFFFF", "nvidia": "76B900", "postgresql": "6BA3D6",
 "mysql": "5FA3D3", "redis": "FF4438", "apachecassandra": "4BB4E0", "docker": "2496ED", "kubernetes": "5B8DEF",
 "jenkins": "D24939", "amazonwebservices": "FF9900", "githubactions": "2088FF", "git": "F05032",
 "github": "FFFFFF", "linux": "FCC624",
}
STACK = [
 ("python", "Python"), ("openjdk", "Java"), ("csharp", "C#"), ("cplusplus", "C++"), ("c", "C"), ("rust", "Rust"),
 ("php", "PHP"), ("javascript", "JavaScript"), ("typescript", "TypeScript"), ("gnubash", "Bash"),
 ("react", "React"), ("angular", "Angular"),
 ("nextdotjs", "Next.js"), ("nestjs", "NestJS"), ("threedotjs", "Three.js"), ("laravel", "Laravel"),
 ("springboot", "Spring Boot"), ("django", "Django"), ("fastapi", "FastAPI"), ("flask", "Flask"),
 ("dotnet", ".NET"), ("pytorch", "PyTorch"), ("tensorflow", "TensorFlow"), ("scikitlearn", "scikit-learn"),
 ("jupyter", "Jupyter"), ("pandas", "Pandas"), ("openai", "OpenAI"), ("claude", "Claude Code"),
 ("huggingface", "Transformers"), ("langchain", "LangChain"), ("langgraph", "LangGraph"), ("crewai", "CrewAI"),
 ("ollama", "Ollama"), ("nvidia", "CUDA"), ("chroma", "ChromaDB"), ("pinecone", "Pinecone"),
 ("postgresql", "PostgreSQL"), ("mysql", "MySQL"), ("redis", "Redis"), ("apachecassandra", "Cassandra"),
 ("docker", "Docker"), ("kubernetes", "Kubernetes"), ("jenkins", "Jenkins"), ("amazonwebservices", "AWS"),
 ("githubactions", "Actions"), ("git", "Git"), ("github", "GitHub"), ("linux", "Linux"),
]


def icon_path(slug):
    s = open(os.path.join(ROOT, "tools", "icons", f"icons_{slug}.svg"), encoding="utf-8").read()
    return re.search(r'<path d="([^"]+)"', s).group(1)


def custom_icon(slug, x, y, size):
    k = size / 24
    if slug == "chroma":  # three overlapping circles
        return (f'<g transform="translate({x},{y}) scale({k})"><circle cx="9" cy="9" r="6" fill="#FF6446" fill-opacity=".9"/>'
                f'<circle cx="15" cy="9" r="6" fill="#FFDE2D" fill-opacity=".85"/><circle cx="12" cy="15" r="6" fill="#327EFF" fill-opacity=".85"/></g>')
    if slug == "pinecone":  # stacked chevrons
        return (f'<g transform="translate({x},{y}) scale({k})" fill="#1FD0A0"><path d="M12 1l4 4h-8z"/><path d="M12 6l6 5H6z"/>'
                f'<path d="M12 11l7 6H5z"/><path d="M11 17h2v6h-2z"/></g>')


def stack():
    W, cols, pitch = 900, 12, 74
    rows = (len(STACK) + cols - 1) // cols
    H = 70 + rows * 92 + 10
    b = [title(24, 34, "stack", f"ls ~/stack | wc -l   # {len(STACK)}")]
    for i, (slug, label) in enumerate(STACK):
        r, c = divmod(i, cols)
        x = 24 + c * 71
        y = 58 + r * 92
        b.append(f'<rect x="{x}" y="{y}" width="62" height="62" rx="10" fill="#0c0c0c" stroke="#1d1d1d"/>')
        b.append(f'<rect x="{x}" y="{y+56}" width="62" height="2" fill="{RED}" opacity="0"><animate attributeName="opacity" values="0;0;.9;0;0" '
                 f'keyTimes="0;{(i%12)/12:.2f};{(i%12)/12+.04:.2f};{(i%12)/12+.1:.2f};1" dur="6s" repeatCount="indefinite"/></rect>')
        ic = custom_icon(slug, x + 16, y + 14, 30)
        if ic is None:
            ic = (f'<g transform="translate({x+16},{y+14}) scale({30/24})"><path d="{icon_path(slug)}" fill="#{BRAND[slug]}"/></g>')
        b.append(ic)
        fs = 10 if len(label) < 10 else 9
        b.append(f'<text x="{x+31}" y="{y+78}" fill="#9a9a9a" font-size="{fs}" text-anchor="middle">{esc(label)}</text>')
    write("stack.svg", svg(W, H, "".join(b)))


# ------------------------------------------------------------------ projects
PROJECTS = [
    ("GetHired", ["Job-search project, now open source."], ["Python", "Jupyter"]),
    ("Data-Analyst-Agent", ["An AI agent that analyses data", "for you."], ["Python"]),
    ("NovaMedica", ["AI platform: medical chatbot, handwritten", "document OCR, drug recommendations."], ["React", "Flask", "Deep Learning"]),
    ("Projet_MLOPS", ["End-to-end MLOps project."], ["Python", "MLOps"]),
]


def projects():
    write("projects_title.svg", svg(900, 52, title(24, 34, "projects", "gh repo list --pinned")))
    for name, lines, tags in PROJECTS:
        W, H = 436, 150
        b = [f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="6" fill="#090909" stroke="#222"/>',
             f'<rect x="1" y="1" width="3" height="{H-2}" fill="{RED}"/>',
             # repo glyph
             f'<rect x="20" y="22" width="12" height="15" rx="2" fill="none" stroke="#8a8a8a" stroke-width="1.6"/><line x1="23" y1="34" x2="29" y2="34" stroke="#8a8a8a" stroke-width="1.4"/>',
             f'<text x="42" y="35" fill="{RED}" font-size="17" font-weight="700">{esc(name)}</text>']
        px = 42 + len(name) * 10.3 + 12
        b.append(f'<rect x="{px:.0f}" y="21" width="46" height="18" rx="9" fill="none" stroke="#2c2c2c"/>'
                 f'<text x="{px+23:.0f}" y="34" fill="#8a8a8a" font-size="10" text-anchor="middle">Public</text>')
        for i, ln in enumerate(lines):
            b.append(f'<text x="20" y="{66+i*20}" fill="#bdbdbd" font-size="13">{esc(ln)}</text>')
        tx = 20
        for i, t in enumerate(tags):
            if i == 0:
                b.append(f'<circle cx="{tx+4}" cy="{H-27}" r="4" fill="{RED}"/>')
                tx += 14
            b.append(f'<text x="{tx}" y="{H-23}" fill="{"#e6e6e6" if i==0 else "#7d7d7d"}" font-size="12" font-weight="{700 if i==0 else 400}">{esc(t)}</text>')
            tx += len(t) * 7.4 + 18
        write(f"project_{name.lower().replace('_','-')}.svg", svg(W, H, "".join(b)))


# ------------------------------------------------------------------ buttons + push
def button(name, label, path_d, color_icon):
    W, H = 200, 46
    body = (f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="6" fill="#0a0a0a" stroke="#2a2a2a"/>'
            f'<rect x="1" y="1" width="3" height="{H-2}" fill="{RED}"/>'
            f'<g transform="translate(20,11) scale(1)"><path d="{path_d}" fill="{color_icon}"/></g>'
            f'<text x="56" y="28" fill="#e8e8e8" font-size="14" font-weight="700">{label}</text>')
    write(name, svg(W, H, body))


def push():
    W, H = 900, 130
    segs, sw = 60, 13
    b = [f'<text x="24" y="32" fill="{RED}" font-size="14" font-weight="700">$</text>'
         f'<text x="42" y="32" fill="#fff" font-size="14" font-weight="700">git push origin main</text>',
         '<text x="24" y="58" fill="#8a8a8a" font-size="12">Enumerating objects: 48, done.</text>',
         '<text x="24" y="78" fill="#8a8a8a" font-size="12">Writing objects: 100% (48/48), done. <tspan fill="#e6e6e6">Open to work.</tspan></text>']
    for i in range(segs):
        t0 = 0.05 + 0.75 * i / segs
        b.append(f'<rect x="{24+i*14}" y="94" width="{sw}" height="14" fill="{RED}" opacity="0.12">'
                 f'<animate attributeName="opacity" values=".12;.12;1;1;.12" keyTimes="0;{t0:.3f};{t0+.012:.3f};.94;1" dur="7s" repeatCount="indefinite"/></rect>')
    write("push.svg", svg(W, H, "".join(b)))


if __name__ == "__main__":
    header(); about(); stack(); projects(); push()
    button("btn_linkedin.svg", "LinkedIn", icon_path("linkedin"), "#e11d2e")
    button("btn_github.svg", "GitHub", icon_path("github"), "#e11d2e")
    print("ok")
