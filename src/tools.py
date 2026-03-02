"""
Drawing tools that the agent can invoke.
These provide structured shape-drawing primitives as an alternative to raw SVG generation.
"""


def make_svg_canvas(width: int = 200, height: int = 200) -> dict:
    """Create a blank SVG canvas."""
    return {
        "width": width,
        "height": height,
        "elements": [],
    }


def add_circle(canvas: dict, cx: int, cy: int, r: int, fill: str = "black", stroke: str = "none") -> dict:
    canvas["elements"].append(
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}"/>'
    )
    return canvas


def add_rect(canvas: dict, x: int, y: int, w: int, h: int, fill: str = "black", stroke: str = "none") -> dict:
    canvas["elements"].append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}"/>'
    )
    return canvas


def add_line(canvas: dict, x1: int, y1: int, x2: int, y2: int, stroke: str = "black", stroke_width: int = 2) -> dict:
    canvas["elements"].append(
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{stroke_width}"/>'
    )
    return canvas


def add_polygon(canvas: dict, points: list[tuple[int, int]], fill: str = "black", stroke: str = "none") -> dict:
    pts = " ".join(f"{x},{y}" for x, y in points)
    canvas["elements"].append(
        f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}"/>'
    )
    return canvas


def add_text(canvas: dict, x: int, y: int, text: str, font_size: int = 16, fill: str = "black") -> dict:
    canvas["elements"].append(
        f'<text x="{x}" y="{y}" font-size="{font_size}" fill="{fill}">{text}</text>'
    )
    return canvas


def add_ellipse(canvas: dict, cx: int, cy: int, rx: int, ry: int, fill: str = "black") -> dict:
    canvas["elements"].append(
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}"/>'
    )
    return canvas


def add_path(canvas: dict, d: str, fill: str = "none", stroke: str = "black", stroke_width: int = 2) -> dict:
    canvas["elements"].append(
        f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>'
    )
    return canvas


def render_canvas(canvas: dict) -> str:
    """Convert a canvas dict to an SVG string."""
    w, h = canvas["width"], canvas["height"]
    elements = "\n  ".join(canvas["elements"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}">\n'
        f'  {elements}\n'
        f'</svg>'
    )
