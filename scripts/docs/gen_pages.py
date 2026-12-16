"""Genera páginas virtuales del sitio MkDocs a partir de ficheros fuente del repositorio.

Una sola fuente de verdad: los ADR, el registro de cambios, el roadmap y la guía de
contribución se editan en la raíz del repositorio y el sitio los publica sin duplicarlos.

  DECISIONES.md   -> decisiones/index.md y decisiones/dec-NN.md
  CHANGELOG.md    -> changelog.md
  PLAN-MEJORA.md  -> roadmap.md
  CONTRIBUTING.md -> proyecto/contribuir.md

Se ejecuta con el plugin mkdocs-gen-files (ver mkdocs.yml).
"""
from __future__ import annotations

import os
import re
from pathlib import Path

import mkdocs_gen_files

ROOT = Path(__file__).resolve().parents[2]
REPO_BLOB = "https://github.com/AmaniGrupo1/AmaniAndroid/blob/master"

ESTADOS_ORDEN = {"Aceptada": 0, "Propuesta": 1, "Pendiente de confirmación": 2, "Sustituida": 3}
ESTADO_ICONO = {
    "Aceptada": ":material-check-circle:{ .success }",
    "Propuesta": ":material-lightbulb-outline:",
    "Pendiente de confirmación": ":material-help-circle-outline:",
    "Sustituida": ":material-archive-outline:",
}


def read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def write(path: str, content: str, edit_source: str | None = None) -> None:
    with mkdocs_gen_files.open(path, "w") as fh:
        fh.write(content)
    if edit_source:
        mkdocs_gen_files.set_edit_path(path, f"../{edit_source}")


# Ficheros de la raíz que el sitio publica como página: sus enlaces se convierten en internos.
SITE_PAGES = {
    "DECISIONES.md": "decisiones/index.md",
    "CHANGELOG.md": "changelog.md",
    "PLAN-MEJORA.md": "roadmap.md",
    "CONTRIBUTING.md": "proyecto/contribuir.md",
}


def rewrite_links(text: str, page: str) -> str:
    """Reescribe los enlaces de un fichero raíz para que funcionen en el sitio.

    - `docs/x.md`              -> enlace relativo a la página del sitio
    - `DECISIONES.md`, etc.    -> la página generada correspondiente
    - cualquier otro fichero   -> URL de GitHub (blob/master)
    """
    here = Path(page).parent

    def relative(target_page: str) -> str:
        return Path(os.path.relpath(target_page, here or ".")).as_posix()

    def repl(m: re.Match[str]) -> str:
        label, target = m.group(1), m.group(2)
        path, _, anchor = target.partition("#")
        suffix = f"#{anchor}" if anchor else ""
        if not path or re.match(r"^(https?:|mailto:)", path):
            return m.group(0)
        if path.startswith("docs/"):
            return f"[{label}]({relative(path[len('docs/'):])}{suffix})"
        if path in SITE_PAGES:
            return f"[{label}]({relative(SITE_PAGES[path])}{suffix})"
        return f"[{label}]({REPO_BLOB}/{path.lstrip('./')}{suffix})"

    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", repl, text)


# --------------------------------------------------------------------------- ADR
def parse_adrs(text: str) -> tuple[str, list[dict]]:
    parts = re.split(r"^## (DEC-\d+) · (.+)$", text, flags=re.M)
    preamble = parts[0]
    adrs = []
    for i in range(1, len(parts), 3):
        ident, title, body = parts[i], parts[i + 1].strip(), parts[i + 2]
        body = re.sub(r"\n---\s*$", "", body.strip("\n")).strip("\n")
        meta = {"Estado": "Aceptada", "Área": "General"}
        lines = []
        for line in body.split("\n"):
            m = re.match(r"^- \*\*(Estado|Área):\*\*\s*(.+)$", line)
            if m:
                meta[m.group(1)] = m.group(2).strip()
            else:
                lines.append(line)
        adrs.append({"id": ident, "title": title, "estado": meta["Estado"], "area": meta["Área"],
                     "body": "\n".join(lines).strip("\n")})
    return preamble, adrs


def generate_adrs() -> None:
    preamble, adrs = parse_adrs(read("DECISIONES.md"))
    intro = re.sub(r"^# .*\n", "", preamble).strip()
    intro = re.sub(r"^>.*$", "", intro, flags=re.M).strip()  # nota de edición: solo para el repo

    rows = ["| ID | Decisión | Área | Estado |", "|---|---|---|---|"]
    for a in adrs:
        icono = ESTADO_ICONO.get(a["estado"], "")
        rows.append(f"| [{a['id']}]({a['id'].lower()}.md) | {a['title']} | {a['area']} | {icono} {a['estado']} |")

    areas: dict[str, int] = {}
    for a in adrs:
        areas[a["area"]] = areas.get(a["area"], 0) + 1
    resumen = " · ".join(f"**{n}** {k}" for k, n in areas.items())

    write(
        "decisiones/index.md",
        f"# Registro de decisiones (ADR)\n\n{intro}\n\n"
        f"Total: **{len(adrs)}** decisiones ({resumen}).\n\n" + "\n".join(rows) + "\n\n"
        "!!! info \"Cómo se mantiene\"\n"
        "    Las decisiones se escriben en [`DECISIONES.md`]"
        f"({REPO_BLOB}/DECISIONES.md) con el formato `## DEC-NN · Título` y los campos "
        "`Estado` y `Área`. Este sitio genera una página por decisión en cada compilación.\n\n"
        "## Siguientes pasos\n\n"
        "- Consulta el [roadmap](../roadmap.md) para ver qué decisiones siguen abiertas.\n"
        "- Lee [Mantener la documentación](../desarrollo/mantener-documentacion.md) para proponer una nueva.\n",
        "DECISIONES.md",
    )

    for n, a in enumerate(adrs):
        slug = a["id"].lower()
        prev_link = f"[← {adrs[n - 1]['id']}]({adrs[n - 1]['id'].lower()}.md)" if n else ""
        next_link = f"[{adrs[n + 1]['id']} →]({adrs[n + 1]['id'].lower()}.md)" if n + 1 < len(adrs) else ""
        nav = " · ".join(x for x in (prev_link, next_link) if x)
        icono = ESTADO_ICONO.get(a["estado"], "")
        write(
            f"decisiones/{slug}.md",
            f"# {a['id']} · {a['title']}\n\n"
            f"| Estado | Área |\n|---|---|\n| {icono} {a['estado']} | {a['area']} |\n\n"
            f"{rewrite_links(a['body'], f'decisiones/{slug}.md')}\n\n"
            "## Siguientes pasos\n\n"
            f"- Vuelve al [registro de decisiones](index.md).\n"
            + (f"- Decisión contigua: {nav}.\n" if nav else ""),
            "DECISIONES.md",
        )


# --------------------------------------------------------------- copias de ficheros raíz
def mirror(source: str, target: str, siguientes: str) -> None:
    text = read(source)
    text = rewrite_links(text, target).rstrip() + "\n"
    if "## Siguientes pasos" not in text:
        text += f"\n## Siguientes pasos\n\n{siguientes}\n"
    write(target, text, source)


generate_adrs()
mirror("CHANGELOG.md", "changelog.md",
       "- Consulta el [roadmap](roadmap.md) para ver lo que viene.\n"
       "- Las decisiones detrás de cada cambio están en el [registro de decisiones](decisiones/index.md).")
mirror("PLAN-MEJORA.md", "roadmap.md",
       "- Revisa las [limitaciones conocidas](proyecto/limitaciones.md).\n"
       "- Las decisiones que condicionan el roadmap están en el [registro de decisiones](decisiones/index.md).")
mirror("CONTRIBUTING.md", "proyecto/contribuir.md",
       "- Lee [Mantener la documentación](../desarrollo/mantener-documentacion.md).\n"
       "- Empieza con la [puesta en marcha](../empezar/puesta-en-marcha.md).")
