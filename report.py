from datetime import datetime
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.utils import ImageReader
from reportlab.platypus import PageBreak, SimpleDocTemplate, Paragraph, Spacer, Table, Image
from reportlab.graphics.shapes import Drawing, Rect, String

def bars(items, color, top):
    d = Drawing(480, 110)
    w = 480 / max(len(items), 1)
    for n, (label, value) in enumerate(items):
        h = 80 * value / max(top, 1)
        d.add(Rect(n * w + 2, 18, w - 4, h, fillColor=colors.HexColor(color), strokeColor=None))
        d.add(String(n * w + w / 2, 6, label, fontSize=7, textAnchor="middle"))
        d.add(String(n * w + w / 2, 22 + h, str(value), fontSize=7, textAnchor="middle"))
    return d

def logo(path, size):
    w, h = ImageReader(path).getSize()
    k = size / max(w, h)
    return Image(path, w * k, h * k)

STYLES = {"Navy": ("#0b2545", "#eaf1fb"), "Cyber Green": ("#0b3d20", "#e8f8ee"), "Crimson": ("#6e0d1e", "#fcedef")}

def make_pdf(out, results, user, org_logo, app_logo, version, theme="Navy", log=()):
    dark, light = [colors.HexColor(x) for x in STYLES[theme]]
    s = getSampleStyleSheet()
    s["Heading2"].textColor = colors.white
    s["Heading2"].backColor = dark
    s["Heading2"].borderPadding = 5
    s["Heading2"].spaceBefore = 16
    s["Heading2"].spaceAfter = 12
    s["Title"].textColor = dark
    P = lambda t, st="BodyText": Paragraph(escape(str(t)), s[st])
    def table(rows):
        t = Table([[P(a), P(b)] for a, b in rows], colWidths=[130, 350])
        t.setStyle([("GRID", (0, 0), (-1, -1), .5, dark), ("ROWBACKGROUNDS", (0, 0), (-1, -1), [light, colors.white]), ("VALIGN", (0, 0), (-1, -1), "TOP")])
        return t
    head = Table([[logo(org_logo or app_logo, 70), P("APK Analysis Report", "Title"), logo(app_logo, 70)]], colWidths=[80, 320, 80])
    head.setStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("BACKGROUND", (0, 0), (-1, -1), light), ("LINEBELOW", (0, 0), (-1, -1), 3, dark)])
    story = [head, P("Prepared by", "Heading2"), table(user),
             P(f"Summary ({len(results)} APK analysed)", "Heading2"),
             table(list(log) or [(r["info"][0][1], f"{r['level']} (score {r['score']})") for r in results])]
    for number, r in enumerate(results, 1):
        story += [PageBreak(), P(f"APK {number} of {len(results)}: {r['info'][0][1]}", "Title"),
                  P("Application details", "Heading2"), table(r["info"]),
                  P(f"Risk: {r['level']} (score {r['score']})", "Heading2")]
        if r["risky"]:
            story += [bars([(f"R{n}", x[1]) for n, x in enumerate(r["risky"], 1)], "#e5484d", 4),
                      table([(f"R{n}. {x[0]}", x[2]) for n, x in enumerate(r["risky"], 1)])]
        else:
            story.append(P("No listed risky permission found."))
        story += [P("SHA-256 character distribution (visual aid only)", "Heading2"),
                  bars([(c, r["sha"].count(c)) for c in "0123456789abcdef"], STYLES[theme][0], max(r["sha"].count(c) for c in r["sha"])),
                  P("Certificate", "Heading2")] + [P(c) for c in r["certs"] or ["Not found"]]
        story += [P("Links found", "Heading2")] + [P(l) for l in r["links"] or ["None"]]
    story += [Spacer(1, 12), P(f"Generated {datetime.now():%d-%m-%Y %H:%M} by QNIC APK Analyzer {version}. Static analysis only; this is an indication, not forensic proof.", "Italic")]
    def page(c, doc):
        w, h = doc.pagesize
        c.setStrokeColor(dark)
        c.setLineWidth(2)
        c.rect(20, 20, w - 40, h - 40)
        c.setFont("Helvetica", 8)
        c.setFillColor(dark)
        c.drawString(34, 28, "QNIC APK Analyzer v" + version + " | Nikhil Choudhary")
        c.drawRightString(w - 34, 28, f"Page {doc.page}")
    SimpleDocTemplate(out, title="APK Analysis Report", author="Nikhil Choudhary").build(story, onFirstPage=page, onLaterPages=page)
