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


def carnet_pdf(alias, dragon_name, element, stage_name, xp, path_label,
               medals, streak, areas, learned, date_text, seal_names=None):
    """Carnet imprimible A4 vertical: progreso y reflexión, sin datos personales."""
    lines = [
        ("Le Nid du Dragon", 26, True),
        ("Carnet de mon dragon", 20, True),
        ("", 12, False),
        (f"Alias : {alias}", 15, False),
        (f"Dragon : {dragon_name}  -  {element}", 15, False),
        (f"Stade : {stage_name}  -  {int(xp)} XP", 15, False),
        (f"Chemin : {path_label or 'pas encore choisi'}", 15, False),
        (f"Sceaux d'unite : {int(medals)}   -   Serie : {int(streak)} jour(s)", 15, False),
        (("Mes sceaux : " + ", ".join(seal_names)) if seal_names else "Mes sceaux : aucun pour le moment", 13, False),
        ("", 12, False),
        ("Mes zones renforcees", 17, True),
    ]
    for label, correct, pct in areas:
        lines.append((f"{label} : {int(correct)} reussites ({int(pct)}%)", 14, False))
    lines += [("", 12, False), ("Aujourd'hui, j'ai appris...", 17, True)]
    if learned:
        for item in learned[:3]:
            lines.append((f"- {str(item)[:90]}", 13, False))
    else:
        lines.append(("- Ecris ta premiere reflexion sur le Mur du Jour !", 13, False))
    lines += [("", 12, False), (f"Date : {date_text}", 13, False),
              ("Colle ce carnet dans ton cahier et montre-le a ta famille.", 13, True)]
    content = ["0.83 0.66 0.16 RG 4 w 28 28 539 786 re S",
               "0.50 0.11 0.11 rg 28 742 539 72 re f", "1 1 1 rg"]
    y = 782
    for text, size, bold in lines:
        if y < 742:
            content.append("0.09 0.07 0.13 rg")
        if text:
            content.append(f"BT /F1 {size} Tf 60 {y} Td ({_escape(text)}) Tj ET")
        y -= size + 12
    stream = "\n".join(content).encode("latin-1")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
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
