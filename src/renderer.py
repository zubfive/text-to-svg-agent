"""
SVG rendering utilities.
Converts SVG strings to PNG images and provides preview helpers.
"""

import os


def save_svg(svg_content: str, filepath: str) -> str:
    """Save SVG string to a file."""
    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
    with open(filepath, "w") as f:
        f.write(svg_content)
    return filepath


def svg_to_png(svg_content: str, output_path: str, width: int = 512, height: int = 512) -> str:
    """Convert SVG string to PNG using cairosvg."""
    import cairosvg

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    cairosvg.svg2png(
        bytestring=svg_content.encode("utf-8"),
        write_to=output_path,
        output_width=width,
        output_height=height,
    )
    return output_path


def display_svg_in_notebook(svg_content: str):
    """Display SVG inline in a Jupyter/Colab notebook."""
    from IPython.display import SVG, display
    display(SVG(svg_content))


def display_png_in_notebook(png_path: str):
    """Display a PNG image in a Jupyter/Colab notebook."""
    from IPython.display import Image, display
    display(Image(filename=png_path))
