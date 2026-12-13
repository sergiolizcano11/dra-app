"""Diploma del dragón en PDF, sin datos personales.

Se genera a mano un PDF sencillo de una página: alias, nombre del
dragón, etapa, medallas y fecha. Sin librerías nuevas, para que no
falle en Streamlit Cloud.
"""


def _escape(text):
    return (str(text).replace("\\", "\\\\").replace("(", "\\(")
            .replace(")", "\\)")
            .encode("latin-1", "replace").decode("latin-1"))


def diploma_pdf(alias, dragon_name, stage_name, medals, xp, date_text):
    """Devuelve los bytes de un diploma apaisado listo para descargar."""
    lines = [
        ("Le Nid du Dragon", 30, 470),
        ("Diplome du dresseur de dragon", 20, 425),
        (f"Alias : {alias}", 17, 360),
        (f"Dragon : {dragon_name}", 17, 328),
        (f"Stade : {stage_name}   -   {int(xp)} XP", 17, 296),
        (f"Medailles d'unite : {int(medals)}", 17, 264),
        (f"Date : {date_text}", 14, 215),
        ("Bravo ! Continue a nourrir ton dragon en francais.", 14, 175),
    ]
    content = []
    # Marco dorado y banda superior.
    content.append("0.83 0.66 0.16 RG 4 w 28 28 786 539 re S")
    content.append("0.50 0.11 0.11 rg 28 500 786 67 re f")
    content.append("1 1 1 rg")
    for text, size, y in lines:
        width = len(text) * size * 0.52
        x = max(40, (842 - width) / 2)
        if y < 500:
            content.append("0.09 0.07 0.13 rg")
        content.append(
            f"BT /F1 {size} Tf {x:.0f} {y} Td ({_escape(text)}) Tj ET"
        )
    stream = "\n".join(content).encode("latin-1")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 842 595] "
        b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n"
        + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>",
    ]
    pdf = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, obj in enumerate(objects, 1):
        offsets.append(len(pdf))
        pdf += f"{i} 0 obj\n".encode() + obj + b"\nendobj\n"
    xref = len(pdf)
    pdf += f"xref\n0 {len(objects) + 1}\n".encode()
    pdf += b"0000000000 65535 f \n"
    for offset in offsets:
        pdf += f"{offset:010d} 00000 n \n".encode()
    pdf += (f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref}\n%%EOF").encode()
    return bytes(pdf)
