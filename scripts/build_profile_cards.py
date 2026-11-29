"""Build the profile's responsive technology and contact artwork from local SVGs."""

from __future__ import annotations

import html
from pathlib import Path
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "assets" / "tech-icons"
SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")

GROUPS = [
    ("Languages", "code", [("Python", "python"), ("C", "c"), ("JavaScript", "javascript"), ("Dart", "dart"), ("TypeScript", "typescript"), ("Java", "java"), ("SQL", None)]),
    ("Web & mobile", "monitor", [("React", "react"), ("CSS", "css3"), ("Vite", "vitejs"), ("Flutter", "flutter"), ("HTML", "html5")]),
    ("Backend & data", "database", [("Node.js", "nodejs"), ("MariaDB", "mariadb"), ("Express", "express"), ("MongoDB", "mongodb"), ("Flask", "flask"), ("Firebase", "firebase")]),
    ("Tools", "wrench", [("Git", "git"), ("GitHub", "github"), ("Docker", "docker"), ("Google Apps Script", "googleappsscript")]),
]

THEMES = {
    "dark": {
        "banner_bg": "#0c0d0d",
        "banner_facet_1": "#15130e",
        "banner_facet_2": "#1d180e",
        "banner_border": "#26241e",
        "card_bg": "#111518",
        "card_border": "#2b3137",
        "name_primary": "#f8f7f1",
        "subtitle": "#d2cdbd",
        "heading_title": "#e6e8eb",
        "heading_caption": "#9ca3af",
        "card_title": "#f3f4f6",
        "card_text": "#e5e7eb",
        "card_subtext": "#9ca3af",
        "name_accent": "#ffd34e",
        "monogram_bg": "#13120e",
        "monogram_outer_ring": "#a77a27",
        "monogram_inner_ring": "#f4c857",
        "monogram_text": "#f4c95a",
        "accent_bar": "#f6c64e",
        "heading_dot": "#ffdd55",
        "heading_dot_glow": "#ffdf58",
        "heading_rule": "#d8af3d",
        "cat_icon_stroke": "#f4d34d",
        "sql_stroke": "#ddb96a",
        "footer_rule": "#bc993e",
        "footer_primary": "#e0be57",
        "footer_secondary": "#9ca3af",
        "mono_icon_fill": "#eef1f2",
        "mariadb_fill": "#c7a285",
        "react_color": None,
        "portfolio_icon_stroke": "#f2e5b8",
        "email_icon_stroke": "#f1f2f0",
        "glow_inner": "#ffd84d",
        "glow_inner_opacity": ".50",
        "glow_mid": "#d18a1a",
        "glow_mid_opacity": ".20",
        "line_start": "#ffdc6b",
        "line_mid": "#ffce42",
        "line_end": "#ffb329",
        "arc": "#d9a63e",
    },
    "light": {
        "banner_bg": "#faf7f0",
        "banner_facet_1": "#f2ebd9",
        "banner_facet_2": "#e9dec4",
        "banner_border": "#e0d5be",
        "card_bg": "#faf8f4",
        "card_border": "#ded7ca",
        "name_primary": "#181a1f",
        "subtitle": "#4b525c",
        "heading_title": "#1f2328",
        "heading_caption": "#59636e",
        "card_title": "#181a1f",
        "card_text": "#24292f",
        "card_subtext": "#59636e",
        "name_accent": "#a87310",
        "monogram_bg": "#ffffff",
        "monogram_outer_ring": "#b8841b",
        "monogram_inner_ring": "#c99628",
        "monogram_text": "#9c6c10",
        "accent_bar": "#c28a18",
        "heading_dot": "#c28816",
        "heading_dot_glow": "#d49a1a",
        "heading_rule": "#c28816",
        "cat_icon_stroke": "#a87310",
        "sql_stroke": "#9c6c10",
        "footer_rule": "#c28816",
        "footer_primary": "#9c6c10",
        "footer_secondary": "#59636e",
        "mono_icon_fill": "#1f2328",
        "mariadb_fill": "#7c4f2b",
        "react_color": "#087ea4",
        "portfolio_icon_stroke": "#a87310",
        "email_icon_stroke": "#1f2328",
        "glow_inner": "#e6a817",
        "glow_inner_opacity": ".24",
        "glow_mid": "#d49415",
        "glow_mid_opacity": ".10",
        "line_start": "#d9a326",
        "line_mid": "#c28816",
        "line_end": "#b07b16",
        "arc": "#b07b16",
    },
}

SVG_START = '<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">'


def get_theme(theme: str) -> dict[str, str | None]:
    if theme not in THEMES:
        raise ValueError(f"Unknown theme: {theme}")
    return THEMES[theme]


def inline_logo(name: str, x: int, y: int, size: int, *, theme: str = "dark") -> str:
    t = get_theme(theme)
    root = ET.parse(ICONS / f"{name}.svg").getroot()
    if root.tag != f"{{{SVG_NS}}}svg":
        raise ValueError(f"{name}: expected an SVG")
    allowed = {"svg", "g", "path", "rect", "circle", "ellipse", "polygon", "polyline", "line", "defs", "linearGradient", "radialGradient", "stop", "title"}
    ids = {}
    for node in root.iter():
        if node.tag.split("}")[-1] not in allowed:
            raise ValueError(f"{name}: unsupported SVG element")
        if "id" in node.attrib:
            old = node.attrib["id"]
            ids[old] = f"logo-{name}-{old}"
            node.set("id", ids[old])
    for node in root.iter():
        for key, value in list(node.attrib.items()):
            if key.lower().startswith("on") or "http://" in value or "https://" in value:
                raise ValueError(f"{name}: external or executable SVG attribute")
            for old, new in ids.items():
                value = value.replace(f"url(#{old})", f"url(#{new})")
                if value == f"#{old}":
                    value = f"#{new}"
            if name == "react" and t["react_color"] and key in {"fill", "stroke"} and value.lower() == "#61dafb":
                value = t["react_color"]
            node.set(key, value)
        if node.tag.endswith("path"):
            if name in {"express", "flask", "github"}:
                node.set("fill", t["mono_icon_fill"])
            elif name == "mariadb":
                node.set("fill", t["mariadb_fill"])
            elif name == "googleappsscript":
                node.set("fill", "url(#apps-gradient)")
    root.set("x", str(x))
    root.set("y", str(y))
    root.set("width", str(size))
    root.set("height", str(size))
    root.set("aria-hidden", "true")
    return ET.tostring(root, encoding="unicode")


def category_icon(kind: str, x: int, y: int, *, theme: str = "dark") -> str:
    t = get_theme(theme)
    shapes = {
        "code": '<path d="M10 5 3 13l7 8M18 5l7 8-7 8M16 3l-4 20"/>',
        "monitor": '<rect x="3" y="4" width="22" height="16" rx="1"/><path d="M14 20v4M9 24h10"/>',
        "database": '<ellipse cx="14" cy="6" rx="10" ry="4"/><path d="M4 6v14c0 2 4.5 4 10 4s10-2 10-4V6M4 13c0 2 4.5 4 10 4s10-2 10-4"/>',
        "wrench": '<path d="M24 4a7 7 0 0 1-9 9L6 23a3 3 0 1 1-4-4l10-9a7 7 0 0 1 9-9l-4 4 1 3 3 1Z"/>',
    }
    return f'<g transform="translate({x} {y})" fill="none" stroke="{t["cat_icon_stroke"]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">{shapes[kind]}</g>'


def sql_icon(x: int, y: int, *, theme: str = "dark") -> str:
    t = get_theme(theme)
    return (
        f'<g transform="translate({x} {y})" fill="none" stroke="{t["sql_stroke"]}" stroke-width="2">'
        '<ellipse cx="15" cy="7" rx="10" ry="4"/><path d="M5 7v15c0 2 4.5 4 10 4s10-2 10-4V7M5 14c0 2 4.5 4 10 4s10-2 10-4"/></g>'
    )


def section_heading(title: str, caption: str, width: int, *, mobile: bool = False, theme: str = "dark") -> str:
    t = get_theme(theme)
    pieces = [
        '<circle cx="15" cy="20" r="13" fill="url(#dot-glow)"/>',
        f'<circle cx="15" cy="20" r="5" fill="{t["heading_dot"]}"/>',
        f'<text x="40" y="26" fill="{t["heading_title"]}" font-family="Segoe UI,Arial,sans-serif" font-size="{16 if mobile else 15}" font-weight="600" letter-spacing="3">{html.escape(title)}</text>',
    ]
    if not mobile:
        pieces.append(f'<path d="M{width - 350} 20h43" stroke="{t["heading_rule"]}" stroke-width="1.5"/>')
        pieces.append(f'<text x="{width - 295}" y="24" fill="{t["heading_caption"]}" font-family="Segoe UI,Arial,sans-serif" font-size="10" letter-spacing="1.4">{html.escape(caption)}</text>')
    return "".join(pieces)


def render_banner(*, mobile: bool = False, theme: str = "dark") -> str:
    t = get_theme(theme)
    width, height = (720, 270) if mobile else (1200, 280)
    if mobile:
        drift = "@keyframes drift{0%{transform:translateX(-150px);opacity:.6}50%{transform:translateX(80px);opacity:1}100%{transform:translateX(-150px);opacity:.6}}"
        facets = f'<path d="M350 270 720 110v160Z" fill="{t["banner_facet_1"]}"/>'
        glow = '<ellipse class="glow" cx="440" cy="275" rx="340" ry="120" fill="url(#glow)"/>'
        trace = '<path class="trace" d="M160 238c170-5 360-30 560-40" fill="none" stroke="url(#line)" stroke-width="2"/>'
        arcs = f'<path d="M555 0c75 23 130 65 165 128" fill="none" stroke="{t["arc"]}" stroke-opacity=".23"/>'
        monogram = (
            f'<circle cx="113" cy="132" r="64" fill="{t["monogram_bg"]}" stroke="{t["monogram_outer_ring"]}" stroke-opacity=".58" stroke-width="1.5"/>'
            f'<circle cx="113" cy="132" r="54" fill="none" stroke="{t["monogram_inner_ring"]}" stroke-opacity=".26"/>'
            f'<text x="113" y="148" text-anchor="middle" fill="{t["monogram_text"]}" font-family="Georgia,serif" font-size="45" letter-spacing="-4">BA</text>'
        )
        title_block = (
            f'<text x="209" y="127" fill="{t["name_primary"]}" font-family="Segoe UI,Arial,sans-serif" font-weight="700" font-size="58" letter-spacing="-1.5">Brian <tspan fill="{t["name_accent"]}">Aquino</tspan></text>'
            f'<text x="211" y="169" fill="{t["subtitle"]}" font-family="Segoe UI,Arial,sans-serif" font-size="23">Software developer &amp; designer</text>'
            f'<path d="M211 191h58" stroke="{t["accent_bar"]}" stroke-width="3" stroke-linecap="round"/>'
        )
    else:
        drift = "@keyframes drift{0%{transform:translateX(-210px);opacity:.6}50%{transform:translateX(125px);opacity:1}100%{transform:translateX(-210px);opacity:.6}}"
        facets = (
            f'<path d="M729 280 1200 90v190Z" fill="{t["banner_facet_1"]}"/>'
            f'<path d="M910 280 1200 158v122Z" fill="{t["banner_facet_2"]}"/>'
        )
        glow = '<ellipse class="glow" cx="710" cy="294" rx="510" ry="135" fill="url(#glow)"/>'
        trace = '<path class="trace" d="M250 250c220-9 394-29 614-48 125-11 236-18 336-17" fill="none" stroke="url(#line)" stroke-width="2"/>'
        arcs = f'<path d="M885 0c110 33 194 98 246 190M985 0c89 34 151 88 195 156" fill="none" stroke="{t["arc"]}" stroke-opacity=".22"/>'
        monogram = (
            f'<circle cx="135" cy="139" r="73" fill="{t["monogram_bg"]}" stroke="{t["monogram_outer_ring"]}" stroke-opacity=".58" stroke-width="1.5"/>'
            f'<circle cx="135" cy="139" r="62" fill="none" stroke="{t["monogram_inner_ring"]}" stroke-opacity=".26"/>'
            f'<text x="135" y="155" text-anchor="middle" fill="{t["monogram_text"]}" font-family="Georgia,serif" font-size="51" letter-spacing="-5">BA</text>'
        )
        title_block = (
            f'<text x="248" y="128" fill="{t["name_primary"]}" font-family="Segoe UI,Arial,sans-serif" font-weight="700" font-size="72" letter-spacing="-2">Brian <tspan fill="{t["name_accent"]}">Aquino</tspan></text>'
            f'<text x="251" y="176" fill="{t["subtitle"]}" font-family="Segoe UI,Arial,sans-serif" font-size="26">Software developer &amp; designer</text>'
            f'<path d="M251 200h72" stroke="{t["accent_bar"]}" stroke-width="3" stroke-linecap="round"/>'
        )

    surface_desc = "dark" if theme == "dark" else "warm ivory"
    return (
        f'{SVG_START.format(width=width, height=height)}\n'
        f'  <title id="title">Brian Aquino</title><desc id="desc">Software developer and designer. An animated gold glow moves gently across a {surface_desc} background.</desc>\n'
        '  <defs>\n'
        f'    <radialGradient id="glow"><stop stop-color="{t["glow_inner"]}" stop-opacity="{t["glow_inner_opacity"]}"/><stop offset=".48" stop-color="{t["glow_mid"]}" stop-opacity="{t["glow_mid_opacity"]}"/><stop offset="1" stop-color="{t["glow_mid"]}" stop-opacity="0"/></radialGradient>\n'
        f'    <linearGradient id="line" x1="0" x2="1"><stop stop-color="{t["line_start"]}" stop-opacity="0"/><stop offset=".55" stop-color="{t["line_mid"]}" stop-opacity=".85"/><stop offset="1" stop-color="{t["line_end"]}" stop-opacity="0"/></linearGradient>\n'
        f'    <clipPath id="clip"><rect width="{width}" height="{height}" rx="18"/></clipPath>\n'
        '  </defs>\n'
        '  <style>\n'
        f'    {drift}\n'
        '    @keyframes trace{0%,100%{opacity:.35}50%{opacity:.8}}\n'
        '    @media (prefers-reduced-motion: no-preference){.glow{animation:drift 12s ease-in-out infinite}.trace{animation:trace 8s ease-in-out infinite}}\n'
        '  </style>\n'
        '  <g clip-path="url(#clip)">\n'
        f'    <rect width="{width}" height="{height}" fill="{t["banner_bg"]}"/>\n'
        f'    {facets}\n'
        f'    {glow}\n'
        f'    {trace}\n'
        f'    {arcs}\n'
        f'    {monogram}\n'
        f'    {title_block}\n'
        '  </g>\n'
        f'  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="18" fill="none" stroke="{t["banner_border"]}"/>\n'
        '</svg>\n'
    )


def render_section_heading_asset(
    title: str,
    caption: str,
    accessible_title: str,
    accessible_desc: str,
    *,
    mobile: bool = False,
    theme: str = "dark",
) -> str:
    t = get_theme(theme)
    width = 480 if mobile else 1200
    return (
        SVG_START.format(width=width, height=42)
        + f'<title id="title">{html.escape(accessible_title)}</title><desc id="desc">{html.escape(accessible_desc)}</desc>'
        + f'<defs><radialGradient id="dot-glow"><stop stop-color="{t["heading_dot_glow"]}" stop-opacity=".55"/><stop offset="1" stop-color="{t["heading_dot_glow"]}" stop-opacity="0"/></radialGradient></defs>'
        + section_heading(title, caption, width, mobile=mobile, theme=theme)
        + '</svg>\n'
    )


def render_selected_work_heading(*, mobile: bool = False, theme: str = "dark") -> str:
    return render_section_heading_asset(
        "SELECTED WORK",
        "SHIPPED WEBSITES AND INTERACTIVE DEMOS.",
        "Selected work",
        "Featured projects built by Brian Aquino.",
        mobile=mobile,
        theme=theme,
    )


def render_tech_cards(*, mobile: bool = False, theme: str = "dark") -> str:
    t = get_theme(theme)
    width = 480 if mobile else 1200
    card_width = 480 if mobile else 288
    card_heights = [72 + ((len(items) + 1) // 2) * 42 + 10 for _, _, items in GROUPS] if mobile else [270] * len(GROUPS)
    gap = 16
    top = 53
    height = top + (sum(card_heights) + gap * (len(GROUPS) - 1) if mobile else card_heights[0])
    desc = "; ".join(f"{group}: " + ", ".join(label for label, _ in items) for group, _, items in GROUPS)
    parts = [
        SVG_START.format(width=width, height=height),
        f'<title id="title">Tech stack</title><desc id="desc">{html.escape(desc)}</desc>',
        f'<defs><radialGradient id="dot-glow"><stop stop-color="{t["heading_dot_glow"]}" stop-opacity=".55"/><stop offset="1" stop-color="{t["heading_dot_glow"]}" stop-opacity="0"/></radialGradient><linearGradient id="apps-gradient" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#4285f4"/><stop offset=".36" stop-color="#34a853"/><stop offset=".67" stop-color="#fbbc05"/><stop offset="1" stop-color="#ea4335"/></linearGradient></defs>',
        section_heading("TECH STACK", "TOOLS FOR IDEAS, DATA AND PEOPLE.", width, mobile=mobile, theme=theme),
    ]
    for index, (title, kind, items) in enumerate(GROUPS):
        card_x = 0 if mobile else index * (card_width + gap)
        card_height = card_heights[index]
        card_y = top + sum(card_heights[:index]) + index * gap if mobile else top
        parts.append(f'<rect x="{card_x + 0.5}" y="{card_y + 0.5}" width="{card_width - 1}" height="{card_height - 1}" rx="15" fill="{t["card_bg"]}" stroke="{t["card_border"]}"/>')
        parts.append(category_icon(kind, card_x + 22, card_y + 22, theme=theme))
        parts.append(f'<text x="{card_x + 63}" y="{card_y + 43}" fill="{t["card_title"]}" font-family="Segoe UI,Arial,sans-serif" font-size="{21 if mobile else 20}" font-weight="600">{html.escape(title)}</text>')
        for position, (label, icon) in enumerate(items):
            col = position % 2
            row = position // 2
            x = card_x + (22 + col * (235 if mobile else 136))
            y = card_y + (72 if mobile else 78) + row * (42 if mobile else 46)
            parts.append(inline_logo(icon, x, y, 30, theme=theme) if icon else sql_icon(x, y, theme=theme))
            text_x = x + 40
            font = 20 if mobile else 19
            if label == "Google Apps Script":
                parts.append(f'<text x="{text_x}" y="{y + 12}" fill="{t["card_text"]}" font-family="Segoe UI,Arial,sans-serif" font-size="{font if mobile else 18}"><tspan x="{text_x}">Google</tspan><tspan x="{text_x}" dy="{font + 3}">Apps Script</tspan></text>')
            else:
                parts.append(f'<text x="{text_x}" y="{y + 22}" fill="{t["card_text"]}" font-family="Segoe UI,Arial,sans-serif" font-size="{font}">{html.escape(label)}</text>')
    parts.append('</svg>\n')
    return "".join(parts)


def render_connect_heading(*, mobile: bool = False, theme: str = "dark") -> str:
    return render_section_heading_asset(
        "LET’S CONNECT",
        "OPEN TO PROJECTS AND COLLABORATION.",
        "Let's connect",
        "Links to Brian's portfolio, LinkedIn, and email.",
        mobile=mobile,
        theme=theme,
    )


def render_contact(title: str, detail: str, kind: str, *, theme: str = "dark") -> str:
    t = get_theme(theme)
    if kind == "portfolio":
        icon = f'<g transform="translate(34 38)" fill="none" stroke="{t["portfolio_icon_stroke"]}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22l-3 3a8 8 0 0 1-11-11l6-6a8 8 0 0 1 11 0M11 14l3-3a8 8 0 0 1 11 11l-6 6a8 8 0 0 1-11 0"/></g>'
    elif kind == "linkedin":
        icon = inline_logo("linkedin", 30, 34, 34, theme=theme)
    elif kind == "email":
        icon = f'<g transform="translate(31 39)" fill="none" stroke="{t["email_icon_stroke"]}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><rect width="32" height="24" rx="2"/><path d="m1 2 15 12L31 2"/></g>'
    else:
        raise ValueError("unknown contact type")
    return (
        SVG_START.format(width=370, height=105)
        + f'<title id="title">{html.escape(title)}</title><desc id="desc">{html.escape(detail)}</desc>'
        + f'<rect x=".5" y=".5" width="369" height="104" rx="14" fill="{t["card_bg"]}" stroke="{t["card_border"]}"/>'
        + icon
        + f'<text x="83" y="44" fill="{t["card_title"]}" font-family="Segoe UI,Arial,sans-serif" font-size="20" font-weight="600">{html.escape(title)} ↗</text>'
        + f'<text x="83" y="72" fill="{t["card_subtext"]}" font-family="Segoe UI,Arial,sans-serif" font-size="15">{html.escape(detail)}</text>'
        + '</svg>\n'
    )


def render_footer(*, mobile: bool = False, theme: str = "dark") -> str:
    t = get_theme(theme)
    width, height = (480, 82) if mobile else (1200, 58)
    if mobile:
        content = (
            f'<path d="M0 17h114M366 17h114" stroke="{t["footer_rule"]}" stroke-width="1.5"/>'
            f'<text x="240" y="22" text-anchor="middle" fill="{t["footer_primary"]}" font-size="13" font-weight="600" letter-spacing="2">SOFTWARE WITH PURPOSE</text>'
            f'<text x="240" y="58" text-anchor="middle" fill="{t["footer_secondary"]}" font-size="13" letter-spacing="2">UPLB · YSES RESIDENT MEMBER</text>'
        )
    else:
        content = (
            f'<path d="M0 29h410M718 29h105" stroke="{t["footer_rule"]}" stroke-width="1.5"/>'
            f'<text x="448" y="34" fill="{t["footer_primary"]}" font-size="13" font-weight="600" letter-spacing="2">SOFTWARE WITH PURPOSE</text>'
            f'<text x="860" y="34" fill="{t["footer_secondary"]}" font-size="13" letter-spacing="2">UPLB · YSES RESIDENT MEMBER</text>'
        )
    return (
        SVG_START.format(width=width, height=height)
        + '<title id="title">Software with purpose</title><desc id="desc">UPLB · YSES resident member</desc>'
        + f'<g font-family="Segoe UI,Arial,sans-serif">{content}</g></svg>\n'
    )


def main() -> None:
    assets = ROOT / "assets"
    files: dict[str, str] = {}
    for theme in ("dark", "light"):
        files.update({
            f"profile-banner-{theme}.svg": render_banner(theme=theme),
            f"profile-banner-{theme}-mobile.svg": render_banner(mobile=True, theme=theme),
            f"selected-work-heading-{theme}.svg": render_selected_work_heading(theme=theme),
            f"selected-work-heading-{theme}-mobile.svg": render_selected_work_heading(mobile=True, theme=theme),
            f"tech-cards-{theme}.svg": render_tech_cards(theme=theme),
            f"tech-cards-{theme}-mobile.svg": render_tech_cards(mobile=True, theme=theme),
            f"connect-heading-{theme}.svg": render_connect_heading(theme=theme),
            f"connect-heading-{theme}-mobile.svg": render_connect_heading(mobile=True, theme=theme),
            f"contact-portfolio-{theme}.svg": render_contact("Portfolio", "See my work and other projects.", "portfolio", theme=theme),
            f"contact-linkedin-{theme}.svg": render_contact("LinkedIn", "Let’s connect.", "linkedin", theme=theme),
            f"contact-email-{theme}.svg": render_contact("Email", "aquinobrianmichael@gmail.com", "email", theme=theme),
            f"profile-footer-{theme}.svg": render_footer(theme=theme),
            f"profile-footer-{theme}-mobile.svg": render_footer(mobile=True, theme=theme),
        })
    for name, contents in files.items():
        ET.fromstring(contents)
        (assets / name).write_text(contents, encoding="utf-8", newline="\n")
    print(f"Generated {len(files)} profile assets.")


if __name__ == "__main__":
    main()
