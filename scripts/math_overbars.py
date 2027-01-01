"""Improve spacing of bar accents in Pandoc's native MathML output."""
import re
import xml.etree.ElementTree as ET


def readable_math_overbars(markup):
    """Reserve an explicit, CSS-controlled gap below Pandoc's bar accents.

    Native MathML's accent layout can leave almost no gap above x, especially
    in bold. A dedicated base row gives just these bars an adjustable ink box;
    all source TeX annotations and other accent/limit structures are retained.
    """
    ns = "http://www.w3.org/1998/Math/MathML"

    def adjust(match):
        try:
            formula = ET.fromstring(match.group())
        except ET.ParseError:
            # Handwritten HTML MathML may use HTML-only entities. Leave it alone.
            return match.group()
        changed = False
        for mover in list(formula.iter("{" + ns + "}mover")):
            if len(mover) != 2:
                continue
            base, accent = mover
            if (accent.tag != "{" + ns + "}mo" or len(accent)
                    or accent.text not in ("\u203e", "\u00af")
                    or mover.get("accent", accent.get("accent", "")).lower() != "true"):
                continue
            if "math-overbar-base" in base.get("class", "").split():
                continue
            row = ET.Element("{" + ns + "}mrow", {"class": "math-overbar-base"})
            mover.remove(base)
            row.append(base)
            mover.insert(0, row)
            changed = True
        if not changed:
            return match.group()
        ET.register_namespace("", ns)
        return ET.tostring(formula, encoding="unicode")

    return re.sub(r"<math\b[^>]*>.*?</math>", adjust, markup, flags=re.DOTALL)
