"""Generate the animated SVGs the README shows (`uv run poe readme-assets`).

Everything is self-contained SVG (CSS keyframes and SMIL, no scripts, fonts or external
files), so GitHub renders the animations when the file is shown through an <img> tag.

What can be read from the repository is: the release version, the number of tools, ADRs and
LLDs. What has to be measured (tests, coverage, rows) is in FACTS below: update it when a
phase closes, together with the README's progress table, then rerun this script.
"""

import json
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
    ("P0", "Foundation", "repo · CI · docs"),
    ("P1", "Data", "schema · 10.7M rows"),
    ("P2", "Core API", "17 routes"),
    ("P3", "MCP gateway", "tools · auth"),
    ("P4", "Resilience", "breakers · chaos"),
    ("P5", "RAG", "85 SOPs · hybrid"),
    ("P6", "AWS", "CDK · canary · SLOs"),
    ("P7", "Agents", "LangGraph · ADK"),
    ("P8", "Polish", "demo · docs site"),
]

FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
CYAN, VIOLET, PINK = "#22d3ee", "#8b5cf6", "#f472b6"
GREEN, AMBER, RED = "#34d399", "#fbbf24", "#fb7185"
INK, MUTED, DIM = "#e2e8f0", "#94a3b8", "#64748b"
CARD, EDGE = "#0e1830", "#263556"

COMMON_CSS = f"""
text{{font-family:{FONT}}}
.mono{{font-family:{MONO}}}
.rise{{animation:rise 1.1s cubic-bezier(.2,.7,.2,1) both}}
@keyframes rise{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
.pulse{{animation:pulse 2.2s ease-in-out infinite}}
@keyframes pulse{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}
"""


def svg(width: int, height: int, body: str, defs: str = "", css: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img">'
        f"<style>{COMMON_CSS}{css}</style><defs>{defs}</defs>{body}</svg>\n"
    )


def t(
    x: float,
    y: float,
    text: str,
    size: int = 16,
    fill: str = INK,
    weight: int = 400,
    anchor: str = "start",
    cls: str = "",
    extra: str = "",
) -> str:
    klass = f' class="{cls}"' if cls else ""
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
        f'text-anchor="{anchor}"{klass} {extra}>{escape(text)}</text>'
    )


def gradient(gid: str, *stops: str, x2: str = "1", y2: str = "0") -> str:
    parts = "".join(
        f'<stop offset="{i / (len(stops) - 1):.2f}" stop-color="{c}"/>' for i, c in enumerate(stops)
    )
    return f'<linearGradient id="{gid}" x1="0" y1="0" x2="{x2}" y2="{y2}">{parts}</linearGradient>'


BG = gradient("bg", "#060a15", "#101a36", x2="1", y2="1")
ACCENT = gradient("accent", CYAN, VIOLET, PINK)
GLOW = (
    '<filter id="glow" x="-50%" y="-50%" width="200%" height="200%">'
    '<feGaussianBlur stdDeviation="4" result="b"/>'
    '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
)
GRID = (
    '<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">'
    f'<path d="M40 0H0V40" fill="none" stroke="{MUTED}" stroke-opacity=".07"/></pattern>'
)


def version() -> str:
    manifest = json.loads((ROOT / ".release-please-manifest.json").read_text(encoding="utf-8"))
    return f"v{manifest['.']}"


def phase_status() -> str:
    done = FACTS["phases_done"]
    last = f"P0–P{done - 1}" if done > 1 else "P0"
    return f"{last} complete  ·  P{done} next" if done < len(PHASES) else f"{last} complete"


def count(pattern: str, directory: str) -> int:
    return len(list((ROOT / directory).glob(pattern)))


# ----------------------------------------------------------------------------- hero


def hero() -> str:
    w, h = 1280, 400
    defs = (
        BG
        + ACCENT
        + GLOW
        + GRID
        + '<filter id="blur" x="-150%" y="-150%" width="400%" height="400%"><feGaussianBlur stdDeviation="70"/></filter>'
        '<path id="rail" d="M190 330 H1030"/>'
    )
    aurora = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}" opacity=".30" filter="url(#blur)">'
        f'<animate attributeName="cx" values="{cx};{cx + dx};{cx}" dur="{dur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="cy" values="{cy};{cy + dy};{cy}" dur="{dur * 1.3:.0f}s" repeatCount="indefinite"/>'
        "</circle>"
        for cx, cy, r, c, dx, dy, dur in [
            (200, 80, 180, CYAN, 220, 60, 16),
            (760, 40, 200, VIOLET, -260, 90, 19),
            (1180, 330, 170, PINK, -300, -80, 22),
        ]
    )
    chips = ""
    for i, (label, sub) in enumerate(
        [
            ("AI agent", "Claude · LangGraph · ADK"),
            ("MCP gateway", "FastMCP · OAuth 2.1"),
            ("Core API", "FastAPI · signed calls"),
            ("PostgreSQL", "pgvector · RLS · ledger"),
        ]
    ):
        cx = 190 + i * 280
        hot = i == 1
        chips += (
            f'<rect x="{cx - 105}" y="298" width="210" height="64" rx="14" fill="{CARD}" '
            f'stroke="{"url(#accent)" if hot else EDGE}" stroke-width="{2 if hot else 1.2}"/>'
            + t(cx, 326, label, 17, INK, 700, "middle")
            + t(cx, 347, sub, 12, MUTED, 400, "middle")
        )
    packets = "".join(
        f'<circle r="5" fill="{CYAN}" filter="url(#glow)"><animateMotion dur="4.5s" begin="{i * 1.5}s" '
        'repeatCount="indefinite"><mpath href="#rail"/></animateMotion></circle>'
        for i in range(3)
    )
    body = (
        f'<rect width="{w}" height="{h}" fill="url(#bg)"/><rect width="{w}" height="{h}" fill="url(#grid)"/>'
        + aurora
        + f'<line x1="190" y1="330" x2="1030" y2="330" stroke="{EDGE}" stroke-width="2" stroke-dasharray="3 7"/>'
        + packets
        + chips
        + f'<g class="rise"><rect x="80" y="44" width="318" height="30" rx="15" fill="{CARD}" stroke="{EDGE}"/>'
        + f'<circle cx="102" cy="59" r="5" fill="{GREEN}" class="pulse"/>'
        + t(
            118,
            64,
            f"{version()}  ·  {phase_status()}",
            13,
            INK,
            600,
            extra=f'style="font-family:{MONO}"',
        )
        + "</g>"
        + '<g class="rise" style="animation-delay:.15s">'
        + '<text x="78" y="178" font-size="96" font-weight="800" fill="url(#accent)">LedgerLens'
        + f'<tspan fill="{INK}" font-weight="300" dx="22">MCP</tspan></text></g>'
        + '<g class="rise" style="animation-delay:.35s">'
        + t(
            80,
            226,
            "A production-grade Model Context Protocol server for a fictional Indian neobank",
            24,
            "#cbd5e1",
        )
        + t(
            80,
            262,
            "UPI · IMPS · NEFT   ·   KYC · AML · disputes   ·   audited, idempotent writes   ·   permission-aware retrieval",
            15,
            MUTED,
            extra=f'style="font-family:{MONO}"',
        )
        + "</g>"
    )
    return svg(w, h, body, defs)


# ----------------------------------------------------------------------------- pipeline

# (number, name, caption lines, refusal, colour, phases that must be done for it to be built)
STAGES = [
    ("1", "Load shed", ["in-flight cap"], "503", RED, 0),
    ("2", "Authenticate", ["JWT · JWKS", "RS256"], "401", RED, 0),
    ("3", "Rate limit", ["2 buckets", "weighted"], "429", AMBER, 0),
    ("4", "Authorize", ["Role + scope", "per tool"], "forbidden", AMBER, 0),
    ("5", "Chaos", ["fault injection"], "P4", DIM, 5),
    ("6", "Deadline", ["request budget"], "P4", DIM, 5),
    ("7", "Tool", ["validate input", "call core-api"], "invalid_argument", AMBER, 0),
    ("8", "Mask", ["per Role", "PII rules"], "never fails", GREEN, 0),
    ("9", "Audit", ["every call", "hash, not args"], "never fails", GREEN, 0),
]


def pipeline() -> str:
    w, h = 1280, 450
    x0, cw, gap, y, ch = 31, 122, 15, 150, 170
    period = 10.0
    cards = ""
    for i, (num, name, lines, code, colour, ready_at) in enumerate(STAGES):
        later = FACTS["phases_done"] < ready_at
        x = x0 + i * (cw + gap)
        centre = x + cw / 2
        delay = (centre - 20) / 1240 * period
        dash = ' stroke-dasharray="5 5"' if later else ""
        cards += (
            f'<g opacity="{0.55 if later else 1}">'
            f'<line x1="{centre}" y1="112" x2="{centre}" y2="{y}" stroke="{EDGE}" stroke-width="2"/>'
            f'<rect class="stage" style="animation-delay:{delay:.2f}s" x="{x}" y="{y}" width="{cw}" height="{ch}" rx="14" '
            f'fill="{CARD}" stroke="{EDGE}" stroke-width="1.4"{dash}/>'
            f'<circle cx="{x + 24}" cy="{y + 28}" r="13" fill="{colour if not later else EDGE}" opacity=".9"/>'
            + t(x + 24, y + 33, num, 13, "#0b1020" if not later else INK, 800, "middle")
            + t(x + 14, y + 74, name, 16, INK, 700)
            + "".join(
                t(x + 14, y + 98 + n * 17, line, 11, MUTED, extra=f'style="font-family:{MONO}"')
                for n, line in enumerate(lines)
            )
            + f'<rect x="{x + 8}" y="{y + ch + 14}" width="{cw - 16}" height="28" rx="14" fill="{colour}" fill-opacity=".14" '
            f'stroke="{colour}" stroke-opacity=".6"{dash}/>'
            + t(
                centre,
                y + ch + 33,
                code,
                10 if len(code) > 12 else (11.5 if len(code) > 9 else 13),
                colour,
                700,
                "middle",
                extra=f'style="font-family:{MONO}"',
            )
            + "</g>"
        )
    css = (
        f".stage{{animation:lit {period}s linear infinite}}"
        f"@keyframes lit{{0%{{stroke:{CYAN};fill:#15264a}}7%{{stroke:{CYAN};fill:#17305c}}16%,100%{{stroke:{EDGE};fill:{CARD}}}}}"
    )
    body = (
        f'<rect width="{w}" height="{h}" fill="url(#bg)"/><rect width="{w}" height="{h}" fill="url(#grid)"/>'
        + t(640, 52, "One tool call, nine gates", 30, INK, 800, "middle")
        + t(
            640,
            80,
            "A request is refused by the first gate it fails and never reaches the next one",
            15,
            MUTED,
            400,
            "middle",
        )
        + f'<line x1="20" y1="112" x2="1260" y2="112" stroke="{EDGE}" stroke-width="2"/>'
        + t(20, 104, "tools/call ▸", 12, CYAN, 700, extra=f'style="font-family:{MONO}"')
        + t(1260, 104, "▸ result", 12, GREEN, 700, "end", extra=f'style="font-family:{MONO}"')
        + cards
        + f'<circle r="7" cy="112" fill="{CYAN}" filter="url(#glow)"><animate attributeName="cx" values="20;1260" '
        f'dur="{period}s" repeatCount="indefinite"/></circle>'
        + (
            t(
                640,
                416,
                "Gates 5 and 6 (fault injection, request deadlines) arrive with the resilience toolkit in P4.",
                13,
                DIM,
                400,
                "middle",
            )
            if any(FACTS["phases_done"] < stage[5] for stage in STAGES)
            else ""
        )
    )
    return svg(w, h, body, BG + GRID + GLOW, css)


# ----------------------------------------------------------------------------- architecture


def box(
    x: int,
    y: int,
    w: int,
    h: int,
    title: str,
    sub: str,
    chips: list[str],
    *,
    dashed: bool = False,
    hot: bool = False,
    tag: str = "",
) -> str:
    stroke = "url(#accent)" if hot else EDGE
    dash = ' stroke-dasharray="6 6"' if dashed else ""
    out = (
        f'<g opacity="{0.6 if dashed else 1}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="{CARD}" '
        f'stroke="{stroke}" stroke-width="{2.2 if hot else 1.4}"{dash}/>'
        + t(x + 18, y + 32, title, 17, INK, 800)
        + t(x + 18, y + 52, sub, 11.5, MUTED, extra=f'style="font-family:{MONO}"')
    )
    if tag:
        out += (
            f'<rect x="{x + w - 54}" y="{y + 14}" width="40" height="20" rx="10" fill="{VIOLET}" fill-opacity=".25"/>'
            + t(x + w - 34, y + 28, tag, 11, "#c4b5fd", 700, "middle")
        )
    for i, chip in enumerate(chips):
        cy = y + 72 + i * 38
        out += (
            f'<rect x="{x + 14}" y="{cy}" width="{w - 28}" height="28" rx="9" fill="#13203f" stroke="{EDGE}"/>'
            + t(x + 26, cy + 19, chip, 12.5, "#cbd5e1")
        )
    return out + "</g>"


def architecture() -> str:
    w, h = 1280, 590
    defs = BG + ACCENT + GLOW + GRID + '<path id="main" d="M230 290 H1060"/>'
    flows = [
        ("M230 290 H330", "MCP · OAuth 2.1", 280),
        ("M660 290 H760", "HMAC-signed", 710),
        ("M1000 290 H1060", "SQL · RLS", 1030),
    ]
    lines = "".join(
        f'<path d="{p}" class="flow" fill="none" stroke="{CYAN}" stroke-width="2.5"/>'
        + t(lx, 270, lab, 10.5, MUTED, 400, "middle")
        for p, lab, lx in flows
    )
    side = (
        f'<path d="M495 70 V90" class="flow slow" fill="none" stroke="{VIOLET}" stroke-width="2" stroke-opacity=".6"/>'
        f'<path d="M495 470 V500" class="flow" fill="none" stroke="{AMBER}" stroke-width="2.5"/>'
        f'<path d="M880 410 V440" class="flow slow" fill="none" stroke="{VIOLET}" stroke-width="2" stroke-opacity=".6"/>'
        f'<path d="M1155 410 V440" class="flow slow" fill="none" stroke="{VIOLET}" stroke-width="2" stroke-opacity=".6"/>'
    )
    packets = "".join(
        f'<circle r="5.5" fill="{PINK}" filter="url(#glow)"><animateMotion dur="5s" begin="{i * 1.25}s" repeatCount="indefinite">'
        '<mpath href="#main"/></animateMotion></circle>'
        for i in range(4)
    )
    live = FACTS["live_tools"]
    body = (
        f'<rect width="{w}" height="{h}" fill="url(#bg)"/><rect width="{w}" height="{h}" fill="url(#grid)"/>'
        + t(30, 52, "Architecture", 30, INK, 800)
        + lines
        + side
        + packets
        + box(
            30,
            190,
            200,
            200,
            "MCP clients",
            "Streamable HTTP",
            ["Claude Desktop", "LangGraph / ADK agents", "Streamlit console"],
            tag="P7",
        )
        + box(
            330,
            90,
            330,
            380,
            "mcp-gateway",
            "FastMCP · stateless · Lambda-ready",
            [
                "Load shedding",
                "JWT · RFC 9728 discovery",
                "Rate limits · weights · fail-soft",
                "Role + scope authorization",
                "PII masking per field",
                "Audit record per call",
            ],
            hot=True,
        )
        + t(
            495,
            452,
            f"{live} tools · {FACTS['resources']} resources · {FACTS['prompts']} prompts",
            12,
            CYAN,
            700,
            "middle",
        )
        + box(
            760,
            150,
            240,
            260,
            "core-api",
            "FastAPI · signed requests",
            [
                "Customers · Accounts",
                "KYC · AML · disputes",
                "Ledger · reconciliation",
                "KB search · RLS ceiling",
            ],
        )
        + box(
            1060,
            150,
            190,
            260,
            "PostgreSQL 16",
            "pgvector",
            ["Double-entry ledger", "Row-level security", "Append-only audit"],
        )
        + box(360, 500, 270, 70, "DynamoDB", "rate-limit buckets · TTL", [])
        + box(360, 14, 270, 56, "Identity provider", "Cognito (P6) · JWKS", [], dashed=True)
        + box(
            760,
            440,
            240,
            66,
            "screening-sim",
            "vendor simulator · chaos",
            [],
            dashed=True,
            tag="P4",
        )
        + box(1060, 440, 190, 66, "SQS · ingest", "hybrid RAG pipeline", [], dashed=True, tag="P5")
    )
    css = (
        ".flow{stroke-dasharray:7 9;animation:flow 1.1s linear infinite}.slow{animation-duration:2.4s}"
        "@keyframes flow{to{stroke-dashoffset:-32}}"
    )
    return svg(w, h, body, defs, css)


# ----------------------------------------------------------------------------- roadmap


def roadmap() -> str:
    w, h = 1280, 280
    done = FACTS["phases_done"]
    xs = [90 + i * 137.5 for i in range(9)]
    y = 118
    nodes = ""
    for i, (code, name, sub) in enumerate(PHASES):
        x = xs[i]
        if i < done:
            nodes += (
                f'<circle cx="{x}" cy="{y}" r="24" fill="url(#accent)" filter="url(#glow)"/>'
                f'<path d="M{x - 9} {y + 1} l6 7 l12 -14" fill="none" stroke="#08101f" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>'
            )
            state = t(x, y + 112, "shipped", 11.5, GREEN, 700, "middle")
        elif i == done:
            nodes += (
                f'<circle cx="{x}" cy="{y}" r="24" fill="{CARD}" stroke="{CYAN}" stroke-width="2.5"/>'
                f'<circle cx="{x}" cy="{y}" r="24" fill="none" stroke="{CYAN}" stroke-width="2">'
                '<animate attributeName="r" values="24;42" dur="2.2s" repeatCount="indefinite"/>'
                '<animate attributeName="stroke-opacity" values=".8;0" dur="2.2s" repeatCount="indefinite"/></circle>'
                + t(x, y + 6, code, 15, CYAN, 800, "middle")
            )
            state = t(x, y + 112, "NEXT", 12, CYAN, 800, "middle", cls="pulse")
        else:
            nodes += (
                f'<circle cx="{x}" cy="{y}" r="24" fill="{CARD}" stroke="{EDGE}" stroke-width="1.6" stroke-dasharray="4 4"/>'
                + t(x, y + 6, code, 15, DIM, 700, "middle")
            )
            state = t(x, y + 112, "planned", 11.5, DIM, 400, "middle")
        nodes += (
            t(x, y + 58, name, 15, INK if i <= done else MUTED, 700, "middle")
            + t(x, y + 80, sub, 11, MUTED, 400, "middle", extra=f'style="font-family:{MONO}"')
            + state
        )
    bar_end = xs[done - 1]
    body = (
        f'<rect width="{w}" height="{h}" fill="url(#bg)"/><rect width="{w}" height="{h}" fill="url(#grid)"/>'
        + t(640, 44, "Roadmap", 30, INK, 800, "middle")
        + f'<line x1="{xs[0]}" y1="{y}" x2="{xs[-1]}" y2="{y}" stroke="{EDGE}" stroke-width="6" stroke-linecap="round"/>'
        + f'<line x1="{xs[0]}" y1="{y}" x2="{xs[0]}" y2="{y}" stroke="url(#accent)" stroke-width="6" stroke-linecap="round">'
        f'<animate attributeName="x2" from="{xs[0]}" to="{bar_end}" dur="2.4s" fill="freeze" calcMode="spline" keySplines=".2 .7 .2 1" keyTimes="0;1"/></line>'
        + nodes
    )
    return svg(w, h, body, BG + ACCENT + GLOW + GRID)


# ----------------------------------------------------------------------------- stats


def stats() -> str:
    w, h = 1280, 190
    adrs = count("[0-9]*.md", "docs/adr")
    llds = count("*.md", "docs/architecture/lld")
    cards = [
        ("MCP TOOLS", str(len(TOOL_SCOPES)), f"{FACTS['live_tools']} live · screening in P4"),
        ("ROLES · SCOPES", f"{len(Role)} · {len(Scope)}", "capped by Role"),
        ("TESTS", FACTS["tests"], f"+ {FACTS['e2e_tests']} end-to-end"),
        ("COVERAGE", FACTS["coverage"], "unit + integration, gate 90%"),
        ("SEEDED ROWS", FACTS["rows"], f"{FACTS['customers']} Customers"),
        ("DECISIONS", str(adrs), f"ADRs · {llds} design docs"),
    ]
    cw, gap = 184, 30
    x0 = (w - (6 * cw + 5 * gap)) / 2
    body = f'<rect width="{w}" height="{h}" fill="url(#bg)"/>'
    for i, (label, value, sub) in enumerate(cards):
        x = x0 + i * (cw + gap)
        body += (
            f'<g class="rise" style="animation-delay:{i * 0.12:.2f}s">'
            f'<rect x="{x}" y="20" width="{cw}" height="150" rx="16" fill="{CARD}" stroke="{EDGE}"/>'
            f'<rect x="{x + 20}" y="20" width="{cw - 40}" height="3" rx="1.5" fill="url(#accent)"/>'
            + t(x + cw / 2, 56, label, 11, MUTED, 700, "middle", extra='letter-spacing="1.6"')
            + t(x + cw / 2, 114, value, 46, "url(#accent)", 800, "middle")
            + t(x + cw / 2, 146, sub, 11.5, MUTED, 400, "middle")
            + "</g>"
        )
    return svg(w, h, body, BG + ACCENT)


# ----------------------------------------------------------------------------- divider


def divider() -> str:
    w, h = 1280, 12
    body = (
        f'<rect y="5" width="{w}" height="2" rx="1" fill="{EDGE}"/>'
        f'<rect y="4" width="260" height="4" rx="2" fill="url(#accent)" filter="url(#glow)">'
        f'<animate attributeName="x" values="-260;1280" dur="5s" repeatCount="indefinite"/></rect>'
    )
    return svg(w, h, body, ACCENT + GLOW)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files = {
        "hero": hero,
        "pipeline": pipeline,
        "architecture": architecture,
        "roadmap": roadmap,
        "stats": stats,
        "divider": divider,
    }
    for name, build in files.items():
        (OUT / f"{name}.svg").write_text(build(), encoding="utf-8", newline="\n")
        print(f"wrote docs/assets/{name}.svg")


if __name__ == "__main__":
    main()
