"""Genera marca/manual-de-marca.html y marca/tokens/* a partir de los valores usados en la app."""
import json, os, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # carpeta marca/

# ---------- Colores (medidos sobre la pieza gráfica original de la Dra. Castillo) ----------
GROUPS = [
  ("Principales", "Los que definen la marca. Úselos en títulos, textos y acciones.", [
    ("ciruela", "Ciruela", "#381048", "Títulos principales. Origen: «Tu dolor»."),
    ("texto", "Ciruela texto", "#401048", "Texto de lectura."),
    ("rosa", "Rosa", "#d23c72", "Frase destacada, acentos, bordes activos. Origen: «merece ser»."),
    ("rosa-profundo", "Rosa profundo", "#ae2a60", "Cifras destacadas, final del degradado. Origen: «entendido»."),
    ("vino", "Vino", "#980848", "Palabras clave y enlaces. Origen: «evaluación adecuada»."),
  ]),
  ("Del logo", "Pertenecen al logo. Úselos con moderación, como apoyo.", [
    ("petroleo", "Petróleo", "#103848", "Nombre «Dra. Karina Castillo» y la K del logo."),
    ("salvia", "Salvia", "#78a8a0", "La C del logo."),
    ("rosa-logo", "Rosa logo", "#de5a8e", "Barra rosa del logo, íconos."),
    ("gineco", "Vino oscuro", "#700840", "«GINECOLOGÍA» en el logo."),
    ("lavanda", "Lavanda", "#a05b97", "Íconos secundarios y hojas."),
  ]),
  ("Fondos y apoyo", "Superficies amplias y detalles suaves.", [
    ("fondo-1", "Rosa niebla", "#fce4ec", "Fondo principal (parte superior)."),
    ("fondo-2", "Rosa pétalo", "#facedf", "Fondo principal (parte inferior)."),
    ("borde", "Borde", "#f2cfdf", "Bordes de tarjetas y separadores."),
    ("texto-suave", "Ciruela suave", "#6e4a6c", "Textos secundarios, notas, fechas."),
    ("blanco", "Blanco", "#ffffff", "Tarjetas sobre el fondo rosa."),
  ]),
  ("Escala de niveles", "Del más claro al más intenso. Para gráficos o escalas (por ejemplo, el termómetro del informe).", [
    ("nivel-1", "Nivel 1", "#f6d3e1", "Bajo."),
    ("nivel-2", "Nivel 2", "#eea3c1", "Leve."),
    ("nivel-3", "Nivel 3", "#d23c72", "Moderado."),
    ("nivel-4", "Nivel 4", "#ae2a60", "Alto."),
    ("nivel-5", "Nivel 5", "#700840", "Muy alto."),
  ]),
]

GRADIENTS = [
  ("boton", "Botón principal", "linear-gradient(105deg, #5a1c5c 0%, #7e2363 38%, #c43a74 76%, #e2508a 100%)",
   "Botones de acción (por ejemplo «Agendar evaluación»). Del ciruela al rosa, como el botón de la pieza original."),
  ("fondo", "Fondo de página", "linear-gradient(180deg, #fce4ec 0%, #fbd9e6 55%, #facedf 100%)",
   "Fondo vertical suave para páginas, historias y documentos."),
  ("frase", "Frase destacada", "linear-gradient(175deg, #d23c72 0%, #c63c6c 45%, #ae2a60 100%)",
   "Relleno de la frase de marca («Tu dolor merece ser entendido.»)."),
  ("linea", "Línea decorativa", "linear-gradient(90deg, #e889ad, #f4c2d6)",
   "Línea corta bajo los títulos (72 px de ancho, 2 px de alto)."),
]

def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def cmyk(h):
  r, g, b = [v / 255 for v in rgb(h)]
  k = 1 - max(r, g, b)
  if k >= 1: return (0, 0, 0, 100)
  return tuple(round(100 * v) for v in ((1 - r - k) / (1 - k), (1 - g - k) / (1 - k), (1 - b - k) / (1 - k), k))
def lum(h):
  def ch(c):
    c /= 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
  r, g, b = rgb(h); return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)
def contrast(a, b):
  la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + 0.05) / (lb + 0.05)
def verdict(c):
  if c >= 7: return "AAA · texto"
  if c >= 4.5: return "AA · texto"
  if c >= 3: return "solo títulos grandes"
  return "solo decorativo"

# ---------- Tokens ----------
os.makedirs(f"{ROOT}/tokens", exist_ok=True)
css = ["/* Tokens de marca · Dra. Karina Castillo · Ginecología", "   Generado a partir de la app del Inventario de Sensibilización Central. */", ":root {"]
tok = {"color": {}, "gradient": {}, "font": {}, "radius": {}, "shadow": {}}
for _, _, cols in GROUPS:
  for key, name, hexv, use in cols:
    css.append(f"  --color-{key}: {hexv};  /* {name}: {use} */")
    tok["color"][key] = {"$value": hexv, "$type": "color", "$description": f"{name}. {use}"}
for key, name, val, use in GRADIENTS:
  css.append(f"  --gradiente-{key}: {val};")
  tok["gradient"][key] = {"$value": val, "$description": f"{name}. {use}"}
FONTS = {"titulo": '"DM Serif Display", Georgia, "Times New Roman", serif',
         "texto": '"Nunito Sans", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif'}
for k, v in FONTS.items():
  css.append(f"  --fuente-{k}: {v};"); tok["font"][k] = {"$value": v, "$type": "fontFamily"}
RADII = {"tarjeta": "22px", "panel": "16px", "campo": "14px", "pequeno": "10px", "pildora": "999px"}
for k, v in RADII.items():
  css.append(f"  --radio-{k}: {v};"); tok["radius"][k] = {"$value": v, "$type": "dimension"}
SHADOWS = {"tarjeta": "0 8px 28px rgba(122, 28, 84, .07)", "tarjeta-destacada": "0 8px 28px rgba(122, 28, 84, .10)",
           "boton": "0 10px 24px rgba(122, 28, 84, .28)", "foco": "0 0 0 4px rgba(210, 60, 114, .15)"}
for k, v in SHADOWS.items():
  css.append(f"  --sombra-{k}: {v};"); tok["shadow"][k] = {"$value": v, "$type": "shadow"}
css.append("}")
css.append("""
/* Fuentes: copie la carpeta fuentes/ junto a este archivo */
@font-face { font-family: "DM Serif Display"; src: url(../fuentes/dm-serif-display-400.woff2) format("woff2"); font-weight: 400; font-display: swap; }
@font-face { font-family: "Nunito Sans"; src: url(../fuentes/nunito-sans-400.woff2) format("woff2"); font-weight: 400; font-display: swap; }
@font-face { font-family: "Nunito Sans"; src: url(../fuentes/nunito-sans-700.woff2) format("woff2"); font-weight: 700; font-display: swap; }
@font-face { font-family: "Nunito Sans"; src: url(../fuentes/nunito-sans-800.woff2) format("woff2"); font-weight: 800; font-display: swap; }
""")
open(f"{ROOT}/tokens/tokens.css", "w").write("\n".join(css))
json.dump(tok, open(f"{ROOT}/tokens/tokens.json", "w"), ensure_ascii=False, indent=2)

# ---------- Manual (HTML) ----------
E = html.escape
def swatch(key, name, hexv, use):
  r, g, b = rgb(hexv); c, m, y, k = cmyk(hexv)
  cw, cf = contrast(hexv, "#ffffff"), contrast(hexv, "#fce4ec")
  light = lum(hexv) > 0.35
  return f"""<div class="sw"><div class="chip-c" style="background:{hexv};{'border:1px solid #f0c6d8;' if hexv.lower() in ('#ffffff',) else ''}color:{'#401048' if light else '#fff'}">{E(name)}</div>
<div class="sw-b"><b>{hexv.upper()}</b><span>RGB {r} · {g} · {b}</span><span>CMYK {c} · {m} · {y} · {k}</span>
<span class="u">{E(use)}</span>
<span class="ct">Sobre blanco: <b>{cw:.2f}:1</b> {verdict(cw)}<br>Sobre rosa niebla: <b>{cf:.2f}:1</b> {verdict(cf)}</span></div></div>"""

blk = lambda gs: "".join(f"<h3>{E(t)}</h3><p class='lead2'>{E(d)}</p><div class='grid'>" + "".join(swatch(*c) for c in cols) + "</div>" for t, d, cols in gs)
colors1, colors2 = blk(GROUPS[:2]), blk(GROUPS[2:])
grad_html = "".join(f"""<div class="gr"><div class="gr-s" style="background:{v}"></div><div><b>{E(n)}</b><p>{E(u)}</p><code>{E(v)}</code></div></div>""" for _, n, v, u in GRADIENTS)

PAGE = open(os.path.join(os.path.dirname(__file__), "manual_template.html")).read()
PAGE = PAGE.replace("{{COLORES1}}", colors1).replace("{{COLORES2}}", colors2).replace("{{DEGRADADOS}}", grad_html)
open(f"{ROOT}/manual-de-marca.html", "w").write(PAGE)
print("ok: tokens.css, tokens.json, manual-de-marca.html")
for _, _, cols in GROUPS:
  for key, name, hexv, use in cols:
    print(f"{name:15s} {hexv}  blanco {contrast(hexv,'#ffffff'):4.1f}  rosa {contrast(hexv,'#fce4ec'):4.1f}")
