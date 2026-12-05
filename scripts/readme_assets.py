"""Generate the figures the README shows (`uv run poe readme-assets`).

An editorial look: warm paper and ink, a serif masthead, hairline rules, small-caps labels and
a single accent. Each figure is written twice, `name.svg` (light) and `name-dark.svg`, and the
README picks one with a <picture> element, so it follows the reader's theme. The figures are
static apart from one slow marker on the request pipeline, which stands still for readers who
ask their system to reduce motion. Everything is self-contained SVG: no scripts, web fonts or
external files, so GitHub shows it through an <img> tag.

What can be read from the repository is: the release version, the number of tools, ADRs and
design docs. What has to be measured (tests, coverage, rows) is in FACTS below: update it when
a phase closes, together with the README's progress table, then rerun this script.
"""

import json
from dataclasses import dataclass
from html import escape
from pathlib import Path

from mcp_gateway.auth.scopes import TOOL_SCOPES, Role, Scope

ROOT = Path(__file__).parents[1]
OUT = ROOT / "docs" / "assets"

# --- Measured by hand when a phase closes (see HANDOFF.md, "Verification status").
FACTS = {
    "tests": "1,325",
    "e2e_tests": "91",
    "coverage": "99%",
    "rows": "10.7M",
    "customers": "5,000",
    "live_tools": 16,
    "resources": 2,
    "prompts": 3,
    "phases_done": 4,  # P0..P3
}

PHASES = [
    ("P0", "Foundation", "repo, CI, docs"),
    ("P1", "Data", "schema, 10.7M rows"),
    ("P2", "Core API", "17 routes"),
    ("P3", "MCP gateway", "tools, auth, limits"),
    ("P4", "Resilience", "breakers, chaos"),
    ("P5", "Retrieval", "85 SOPs, hybrid"),
    ("P6", "AWS", "CDK, canary, SLOs"),
    ("P7", "Agents", "LangGraph, ADK"),
    ("P8", "Polish", "demo, docs site"),
]

SERIF = (
    "'Iowan Old Style','Palatino Linotype',Palatino,'Book Antiqua',Georgia,'Times New Roman',serif"
)
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"


@dataclass(frozen=True)
class Theme:
    name: str
    paper: str
    ink: str
    muted: str
    rule: str
    accent: str


LIGHT = Theme("light", "#f6f3ec", "#1b1d22", "#6c6f78", "#d8d2c4", "#b4451f")
DARK = Theme("dark", "#15161b", "#ece8df", "#9b9ba4", "#2d2f38", "#e39063")


def svg(width: int, height: int, th: Theme, body: str, css: str = "", defs: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img">'
        f"<style>text{{font-family:{SANS}}}.serif{{font-family:{SERIF}}}.mono{{font-family:{MONO}}}{css}</style>"
        f"<defs>{defs}</defs>"
        f'<rect width="{width}" height="{height}" fill="{th.paper}"/>{body}</svg>\n'
    )


def text(
    x: float,
    y: float,
    content: str,
    size: float,
    fill: str,
    *,
    cls: str = "",
    weight: int = 400,
    anchor: str = "start",
    spacing: float = 0,
    style: str = "",
) -> str:
    klass = f' class="{cls}"' if cls else ""
    tracking = f' letter-spacing="{spacing}"' if spacing else ""
    italic = ' font-style="italic"' if style == "italic" else ""
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
        f'text-anchor="{anchor}"{klass}{tracking}{italic}>{escape(content)}</text>'
    )


def caps(
    x: float,
    y: float,
    content: str,
    th: Theme,
    *,
    size: float = 13,
    fill: str = "",
    anchor: str = "start",
) -> str:
    """Small caps: uppercase, letter-spaced sans."""
    return text(
        x, y, content.upper(), size, fill or th.muted, weight=600, anchor=anchor, spacing=2.2
    )


def hline(x1: float, x2: float, y: float, th: Theme, width: float = 1) -> str:
    return (
        f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{th.rule}" stroke-width="{width}"/>'
    )


def vline(x: float, y1: float, y2: float, th: Theme) -> str:
    return f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="{th.rule}" stroke-width="1"/>'


def version() -> str:
    manifest = json.loads((ROOT / ".release-please-manifest.json").read_text(encoding="utf-8"))
    return f"v{manifest['.']}"


def phase_status() -> str:
    done = FACTS["phases_done"]
    if done >= len(PHASES):
        return "All phases complete"
    return "Phase 0 complete" if done == 1 else f"Phases 0–{done - 1} complete"


def count(pattern: str, directory: str) -> int:
    return len(list((ROOT / directory).glob(pattern)))


MARGIN, WIDTH = 60, 1280


# ----------------------------------------------------------------------------- masthead


def masthead(th: Theme) -> str:
    h = 270
    body = (
        caps(MARGIN, 44, "A Model Context Protocol server", th)
        + text(
            WIDTH - MARGIN,
            44,
            f"{version()}  ·  {phase_status()}".upper(),
            13,
            th.muted,
            weight=600,
            anchor="end",
            spacing=2.2,
        )
        + hline(MARGIN, WIDTH - MARGIN, 62, th, 2)
        + f'<text x="{MARGIN - 3}" y="160" class="serif" font-size="98" font-weight="500" fill="{th.ink}" '
        f'letter-spacing="-1.5">LedgerLens<tspan fill="{th.accent}" font-style="italic" font-weight="400" dx="20">MCP</tspan></text>'
        + text(
            MARGIN,
            208,
            "Agents investigate customers, payments, KYC and AML at a fictional Indian neobank,",
            25,
            th.muted,
            cls="serif",
            style="italic",
        )
        + text(
            MARGIN,
            240,
            "take audited, idempotent actions, and search policy with permission-aware retrieval.",
            25,
            th.muted,
            cls="serif",
            style="italic",
        )
    )
    return svg(WIDTH, h, th, body)


# ----------------------------------------------------------------------------- by the numbers


def stats(th: Theme) -> str:
    h = 168
    adrs, llds = count("[0-9]*.md", "docs/adr"), count("*.md", "docs/architecture/lld")
    cells = [
        ("Tools", str(len(TOOL_SCOPES)), f"{FACTS['live_tools']} live"),
        ("Roles · scopes", f"{len(Role)} · {len(Scope)}", "least privilege"),
        ("Tests", FACTS["tests"], f"+ {FACTS['e2e_tests']} end to end"),
        ("Coverage", FACTS["coverage"], "gate is 90%"),
        ("Seeded rows", FACTS["rows"], f"{FACTS['customers']} Customers"),
        ("Decisions", str(adrs), f"ADRs, {llds} design docs"),
    ]
    span = (WIDTH - 2 * MARGIN) / len(cells)
    body = hline(MARGIN, WIDTH - MARGIN, 24, th, 2) + hline(MARGIN, WIDTH - MARGIN, h - 24, th)
    for i, (label, value, sub) in enumerate(cells):
        x = MARGIN + i * span
        if i:
            body += vline(x, 44, h - 44, th)
        body += (
            caps(x + 22, 58, label, th, size=12)
            + text(x + 22, 112, value, 50, th.ink, cls="serif", weight=500)
            + text(x + 22, 138, sub, 15, th.muted)
        )
    return svg(WIDTH, h, th, body)


# ----------------------------------------------------------------------------- architecture


def frame(
    x: int, y: int, w: int, h: int, th: Theme, *, hot: bool = False, planned: bool = False
) -> str:
    stroke = th.accent if hot else (th.muted if planned else th.ink)
    dash = ' stroke-dasharray="5 5"' if planned else ""
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="none" stroke="{stroke}" '
        f'stroke-width="{2 if hot else 1.2}"{dash}/>'
    )


def panel(
    x: int,
    y: int,
    w: int,
    h: int,
    title: str,
    lines: list[str],
    th: Theme,
    *,
    hot: bool = False,
    planned: bool = False,
    note: str = "",
) -> str:
    ink = th.muted if planned else th.ink
    out = frame(x, y, w, h, th, hot=hot, planned=planned) + text(
        x + 20, y + 34, title, 21, ink, cls="serif", weight=600
    )
    if note:
        out += caps(x + w - 18, y + 31, note, th, size=11, anchor="end")
    for i, line in enumerate(lines):
        out += text(x + 20, y + 66 + i * 27, line, 15.5, th.muted)
    return out


def arrow(x1: int, x2: int, y: int, label: str, th: Theme) -> str:
    mid = (x1 + x2) / 2
    return (
        f'<line x1="{x1}" y1="{y}" x2="{x2 - 7}" y2="{y}" stroke="{th.ink}" stroke-width="1.4"/>'
        f'<path d="M{x2 - 10} {y - 5} L{x2} {y} L{x2 - 10} {y + 5}" fill="none" stroke="{th.ink}" stroke-width="1.4"/>'
        + text(mid, y - 12, label, 13, th.muted, anchor="middle")
    )


def architecture(th: Theme) -> str:
    h = 600
    live = FACTS["live_tools"]
    mid = 262  # the horizontal axis the three arrows run along
    body = (
        caps(MARGIN, 44, "Architecture", th)
        + hline(MARGIN, WIDTH - MARGIN, 62, th, 2)
        + panel(
            60,
            mid - 75,
            190,
            150,
            "MCP clients",
            ["Claude Desktop", "Agents", "Console"],
            th,
            note="P7",
        )
        + panel(
            340,
            112,
            340,
            300,
            "mcp-gateway",
            [
                "Load shedding",
                "JWT, RFC 9728 discovery",
                "Rate limits, weighted, fail-soft",
                "Role and scope authorization",
                "PII masking per field",
                "An audit record per call",
            ],
            th,
            hot=True,
        )
        + text(
            360,
            392,
            f"{live} tools · {FACTS['resources']} resources · {FACTS['prompts']} prompts",
            15,
            th.accent,
            weight=600,
        )
        + panel(
            780,
            mid - 100,
            230,
            200,
            "core-api",
            [
                "Customers, Accounts",
                "KYC, AML, disputes",
                "Ledger, reconciliation",
                "Knowledge search, RLS",
            ],
            th,
        )
        + panel(
            1090, mid - 100, 130, 200, "Postgres", ["pgvector", "Ledger", "RLS", "Audit log"], th
        )
        + arrow(250, 340, mid, "OAuth 2.1", th)
        + arrow(680, 780, mid, "HMAC-signed", th)
        + arrow(1010, 1090, mid, "SQL", th)
        + vline(510, 412, 452, th)
        + panel(340, 452, 340, 86, "DynamoDB", ["Rate-limit buckets"], th)
        + panel(
            780, 420, 230, 96, "screening-sim", ["Vendor simulator"], th, planned=True, note="P4"
        )
        + panel(
            1020, 420, 200, 96, "SQS + ingest", ["Hybrid retrieval"], th, planned=True, note="P5"
        )
        + text(
            MARGIN,
            568,
            "Fig. 1   The gateway is the only thing clients talk to; it holds no domain state.",
            16,
            th.muted,
            cls="serif",
            style="italic",
        )
    )
    return svg(WIDTH, h, th, body)


# ----------------------------------------------------------------------------- pipeline

# (number, name, caption lines, what refuses, phases that must be done for it to be built)
STAGES = [
    ("1", "Load shed", ["in-flight cap"], "503", 0),
    ("2", "Authenticate", ["JWT, JWKS", "RS256"], "401", 0),
    ("3", "Rate limit", ["two buckets", "weighted"], "429", 0),
    ("4", "Authorize", ["Role and scope", "per tool"], "forbidden", 0),
    ("5", "Chaos", ["fault injection"], "P4", 5),
    ("6", "Deadline", ["request budget"], "P4", 5),
    ("7", "Tool", ["validate input", "call core-api"], "bad input", 0),
    ("8", "Mask", ["per Role", "PII rules"], "—", 0),
    ("9", "Audit", ["every call", "hash, not args"], "—", 0),
]


def pipeline(th: Theme) -> str:
    h = 400
    span = (WIDTH - 2 * MARGIN) / len(STAGES)
    done = FACTS["phases_done"]
    body = (
        caps(MARGIN, 44, "One tool call, nine gates", th)
        + hline(MARGIN, WIDTH - MARGIN, 62, th, 2)
        + text(
            MARGIN,
            112,
            "A request is refused by the first gate it fails.",
            30,
            th.ink,
            cls="serif",
            weight=500,
        )
        + text(
            MARGIN,
            148,
            "It never reaches the next one, and a refusal never reaches the tool.",
            20,
            th.muted,
            cls="serif",
            style="italic",
        )
        + hline(MARGIN, WIDTH - MARGIN, 190, th)
    )
    for i, (num, name, lines, refuses, ready_at) in enumerate(STAGES):
        later = done < ready_at
        x = MARGIN + i * span
        ink = th.muted if later else th.ink
        if i:
            body += vline(x, 204, 340, th)
        body += (
            text(x + 18, 256, num, 52, th.rule if later else th.ink, cls="serif", weight=400)
            + text(x + 18, 294, name, 18, ink, weight=600)
            + "".join(
                text(x + 18, 318 + n * 20, line, 14.5, th.muted) for n, line in enumerate(lines)
            )
            + text(
                x + 18, 372, refuses, 14, th.muted if later else th.accent, cls="mono", weight=600
            )
            + (
                f'<line x1="{x + 18}" y1="344" x2="{x + span - 18}" y2="344" stroke="{th.rule}" stroke-dasharray="3 4"/>'
                if later
                else ""
            )
        )
    marker = f'<circle class="sweep" cx="{MARGIN}" cy="190" r="4.5" fill="{th.accent}"/>'
    css = (
        f".sweep{{animation:sweep 20s linear infinite}}@keyframes sweep{{to{{transform:translateX({WIDTH - 2 * MARGIN}px)}}}}"
        "@media (prefers-reduced-motion:reduce){.sweep{animation:none}}"
    )
    caption = ""
    if any(done < s[4] for s in STAGES):
        caption = text(
            WIDTH - MARGIN,
            140,
            "Gates 5 and 6 arrive in P4.",
            16,
            th.muted,
            anchor="end",
            cls="serif",
            style="italic",
        )
    return svg(WIDTH, h, th, body + marker + caption, css)


# ----------------------------------------------------------------------------- roadmap


def roadmap(th: Theme) -> str:
    h = 250
    done = FACTS["phases_done"]
    span = (WIDTH - 2 * MARGIN) / len(PHASES)
    y = 118
    body = caps(MARGIN, 44, "Roadmap", th) + hline(MARGIN, WIDTH - MARGIN, 62, th, 2)
    body += hline(MARGIN + span / 2, WIDTH - MARGIN - span / 2, y, th, 1.5)
    body += (
        f'<line x1="{MARGIN + span / 2}" y1="{y}" x2="{MARGIN + span * (done - 0.5)}" y2="{y}" '
        f'stroke="{th.ink}" stroke-width="2"/>'
    )
    for i, (_, name, sub) in enumerate(PHASES):
        cx = MARGIN + span * (i + 0.5)
        if i < done:
            node = f'<circle cx="{cx}" cy="{y}" r="17" fill="{th.ink}"/>' + text(
                cx, y + 6, str(i), 17, th.paper, cls="serif", weight=600, anchor="middle"
            )
            status = caps(cx, y + 104, "shipped", th, size=11.5, fill=th.ink, anchor="middle")
        elif i == done:
            node = (
                f'<circle cx="{cx}" cy="{y}" r="17" fill="{th.paper}" stroke="{th.accent}" stroke-width="2.4"/>'
                + text(cx, y + 6, str(i), 17, th.accent, cls="serif", weight=600, anchor="middle")
            )
            status = caps(cx, y + 104, "next", th, size=11.5, fill=th.accent, anchor="middle")
        else:
            node = (
                f'<circle cx="{cx}" cy="{y}" r="17" fill="{th.paper}" stroke="{th.rule}" stroke-width="1.6"/>'
                + text(cx, y + 6, str(i), 17, th.muted, cls="serif", anchor="middle")
            )
            status = caps(cx, y + 104, "planned", th, size=11.5, anchor="middle")
        body += (
            node
            + text(
                cx, y + 52, name, 17, th.ink if i <= done else th.muted, weight=600, anchor="middle"
            )
            + text(cx, y + 76, sub, 14, th.muted, anchor="middle")
            + status
        )
    return svg(WIDTH, h, th, body)


FIGURES = {
    "masthead": masthead,
    "stats": stats,
    "architecture": architecture,
    "pipeline": pipeline,
    "roadmap": roadmap,
}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    for name, build in FIGURES.items():
        for th, suffix in ((LIGHT, ""), (DARK, "-dark")):
            (OUT / f"{name}{suffix}.svg").write_text(build(th), encoding="utf-8", newline="\n")
        print(f"wrote docs/assets/{name}.svg and {name}-dark.svg")


if __name__ == "__main__":
    main()
