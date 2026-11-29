#!/usr/bin/env python3
"""Generuje README.md na podstawie apps.json (jedno źródło danych)."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APPS_FILE = ROOT / "apps.json"
README_FILE = ROOT / "README.md"

PLATFORM_ICONS = {
    "macOS": "🍎",
    "Windows": "🪟",
    "Linux": "🐧",
    "iOS": "📱",
    "Android": "🤖",
    "Web": "🌐",
}

TAG_ICONS = {
    "Open Source": "🔓",
    "Darmowe": "🆓",
    "Freemium": "💎",
    "Płatne": "💳",
}


def github_slug(text: str) -> str:
    slug = text.strip().lower()
    slug = re.sub(r"[^\w\s-]", "", slug, flags=re.UNICODE)
    slug = re.sub(r"\s+", "-", slug)
    return slug


def format_app(app: dict) -> str:
    name = app["name"]
    url = app.get("url", "").strip()
    github = app.get("github", "").strip()
    desc = app.get("description", "").strip()
    note = app.get("note", "").strip()

    title = f"**[{name}]({url})**" if url else f"**{name}**"
    icons = []
    if url and url != github:
        icons.append(
            f'<a href="{url}" title="Oficjalna strona">'
            f'<img src="assets/icons/globe.svg" width="13" height="13" alt="WWW">'
            f"</a>"
        )
    if github:
        icons.append(
            f'<a href="{github}" title="Repozytorium GitHub">'
            f'<img src="assets/icons/github.svg" width="13" height="13" alt="GitHub">'
            f"</a>"
        )
    icons_str = (" " + " ".join(icons)) if icons else ""
    title_line = f"- {title}{icons_str}"

    desc_line = f"{desc} *({note})*" if note else desc

    chips = []
    if app.get("top"):
        chips.append("`⭐ Top`")
    if app.get("status") == "testing":
        chips.append("`🧪 W testach`")
    elif app.get("status") == "watching":
        chips.append("`👀 Obserwacja`")
    for p in app.get("platforms", []):
        ico = PLATFORM_ICONS.get(p, "")
        chips.append(f"`{ico} {p}`" if ico else f"`{p}`")
    for t in app.get("tags", []):
        ico = TAG_ICONS.get(t, "")
        chips.append(f"`{ico} {t}`" if ico else f"`{t}`")

    details = []
    if desc_line:
        details.append(desc_line)
    if chips:
        details.append(" ".join(chips))

    if details:
        return f"{title_line} <sub>{' '.join(details)}</sub>"
    return title_line


def build_readme(data: dict) -> str:
    title = data.get("title", "MyFavApps")
    intro = data.get("intro", "")
    categories = data.get("categories", [])
    apps = data.get("apps", [])

    toc_lines = [
        f"- [{c['icon']} {c['name']}](#{github_slug(c['name'])})"
        for c in categories
        if any(a.get("category") == c["id"] for a in apps)
    ]
    toc_lines.append("- [📄 Licencja](#licencja)")

    sections = []
    for c in categories:
        items = [a for a in apps if a.get("category") == c["id"]]
        if not items:
            continue
        body = "\n".join(format_app(a) for a in items)
        sections.append(f"## {c['icon']} {c['name']}\n\n{body}")

    sections_md = "\n\n".join(sections)

    return f"""<!-- Ten plik jest generowany automatycznie z apps.json przez scripts/sync_readme.py -->
# ⭐ {title}

[![License: CC0-1.0](https://img.shields.io/badge/Licencja-CC0_1.0-lightgrey.svg?style=flat-square)](LICENSE)
[![GitHub Pages](https://img.shields.io/badge/Strona-miclow86.github.io%2FMyFavApps-2563eb?style=flat-square)](https://miclow86.github.io/MyFavApps/)
![Pozycje](https://img.shields.io/badge/Pozycje-{len(apps)}-blue?style=flat-square)
![Platformy](https://img.shields.io/badge/Platformy-macOS_%7C_Windows_%7C_iOS_%7C_Android_%7C_Web-informational?style=flat-square)

<!-- Miejsce na własny wstęp (edytuj pole "intro" w apps.json) -->
> {intro}
>
> 🌐 **Wersja interaktywna (wyszukiwarka, filtry, tryb jasny/ciemny):** [miclow86.github.io/MyFavApps](https://miclow86.github.io/MyFavApps/)

## 🧭 Spis treści

{chr(10).join(toc_lines)}

## 🏷️ Legenda

**Model i licencja:**
- `🔓 Open Source`: otwarty kod źródłowy
- `🆓 Darmowe`: bezpłatne
- `💎 Freemium`: wersja darmowa + płatne funkcje
- `💳 Płatne`: jednorazowy zakup lub subskrypcja

**Status:**
- `⭐ Top`: szczególnie polecane
- `🧪 W testach`: aplikacja w trakcie sprawdzania
- `👀 Obserwacja`: aplikacja obserwowana (do sprawdzenia w przyszłości)

**Platformy:**
`🍎 macOS` `🪟 Windows` `🐧 Linux` `📱 iOS` `🤖 Android` `🌐 Web`

---

{sections_md}

---

## 📄 Licencja

Ten projekt jest udostępniany na licencji [CC0 1.0 Universal](LICENSE). Możesz swobodnie kopiować, modyfikować i wykorzystywać zawartość tej listy w dowolnym celu.
"""


def main() -> None:
    data = json.loads(APPS_FILE.read_text(encoding="utf-8"))
    readme = build_readme(data)
    README_FILE.write_text(readme, encoding="utf-8")
    print(f"Zaktualizowano README.md ({len(data.get('apps', []))} pozycji).")


if __name__ == "__main__":
    main()
