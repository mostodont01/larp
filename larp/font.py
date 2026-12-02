"""A small 5-row block font for big banners."""

GLYPHS = {
    "A": [" ### ", "#   #", "#####", "#   #", "#   #"],
    "B": ["#### ", "#   #", "#### ", "#   #", "#### "],
    "C": [" ####", "#    ", "#    ", "#    ", " ####"],
    "D": ["#### ", "#   #", "#   #", "#   #", "#### "],
    "E": ["#####", "#    ", "#### ", "#    ", "#####"],
    "F": ["#####", "#    ", "#### ", "#    ", "#    "],
    "G": [" ####", "#    ", "#  ##", "#   #", " ####"],
    "H": ["#   #", "#   #", "#####", "#   #", "#   #"],
    "I": ["###", " # ", " # ", " # ", "###"],
    "J": ["  ###", "   # ", "   # ", "#  # ", " ##  "],
    "K": ["#   #", "#  # ", "###  ", "#  # ", "#   #"],
    "L": ["#    ", "#    ", "#    ", "#    ", "#####"],
    "M": ["#   #", "## ##", "# # #", "#   #", "#   #"],
    "N": ["#   #", "##  #", "# # #", "#  ##", "#   #"],
    "O": [" ### ", "#   #", "#   #", "#   #", " ### "],
    "P": ["#### ", "#   #", "#### ", "#    ", "#    "],
    "Q": [" ### ", "#   #", "# # #", "#  # ", " ## #"],
    "R": ["#### ", "#   #", "#### ", "#  # ", "#   #"],
    "S": [" ####", "#    ", " ### ", "    #", "#### "],
    "T": ["#####", "  #  ", "  #  ", "  #  ", "  #  "],
    "U": ["#   #", "#   #", "#   #", "#   #", " ### "],
    "V": ["#   #", "#   #", "#   #", " # # ", "  #  "],
    "W": ["#   #", "#   #", "# # #", "## ##", "#   #"],
    "X": ["#   #", " # # ", "  #  ", " # # ", "#   #"],
    "Y": ["#   #", " # # ", "  #  ", "  #  ", "  #  "],
    "Z": ["#####", "   # ", "  #  ", " #   ", "#####"],
    "6": [" ### ", "#    ", "#### ", "#   #", " ### "],
    "7": ["#####", "   # ", "  #  ", " #   ", " #   "],
    "!": ["#", "#", "#", " ", "#"],
    " ": ["   ", "   ", "   ", "   ", "   "],
}
HEIGHT = 5


def render(text: str, block: str = "█") -> list[str]:
    """One line of text as HEIGHT rows of big letters."""
    rows = [""] * HEIGHT
    for i, ch in enumerate(text.upper()):
        g = GLYPHS.get(ch, GLYPHS[" "])
        for r in range(HEIGHT):
            rows[r] += ("" if i == 0 else " ") + g[r]
    return [r.replace("#", block) for r in rows]


def render_fit(text: str, width: int, block: str = "█") -> list[str]:
    """Big text, broken into one word per line if it doesn't fit the width.

    Falls back to the plain text when even one word is too wide.
    """
    rows = render(text, block)
    if len(rows[0]) <= width:
        return rows
    out: list[str] = []
    for word in text.split():
        w = render(word, block)
        if len(w[0]) > width:
            return [text]
        if out:
            out.append("")
        out.extend(w)
    return out
