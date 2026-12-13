"""Génération PDF : dossier membre / écolage et badges professionnels imprimables."""
from io import BytesIO
from datetime import date

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, HRFlowable
)
from reportlab.pdfgen import canvas
from reportlab.lib.enums import TA_CENTER


PRIMARY = colors.Color(0.77, 0.12, 0.23)   # #c41e3a
PRIMARY_DARK = colors.Color(0.60, 0.09, 0.18)
DARK = colors.Color(0.06, 0.06, 0.10)
DARK2 = colors.Color(0.10, 0.10, 0.16)
GRAY = colors.Color(0.40, 0.40, 0.45)
GOLD = colors.Color(0.83, 0.69, 0.22)
WHITE = colors.white


def _safe(val, default="—"):
    return str(val) if val not in (None, "") else default


def generate_member_dossier_pdf(member):
    """Dossier complet du membre + infos écolage (A4, imprimable)."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=15 * mm, bottomMargin=15 * mm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'TitleFR', parent=styles['Title'], fontSize=18, textColor=PRIMARY,
        spaceAfter=6, alignment=TA_CENTER,
    )
    h2 = ParagraphStyle(
        'H2FR', parent=styles['Heading2'], fontSize=12, textColor=DARK,
        spaceBefore=12, spaceAfter=6,
    )
    body = ParagraphStyle('BodyFR', parent=styles['Normal'], fontSize=10, leading=14)
    small = ParagraphStyle(
        'SmallFR', parent=styles['Normal'], fontSize=8, textColor=GRAY, alignment=TA_CENTER,
    )

    story = []
    story.append(Paragraph("MMA ACADEMY MADAGASCAR", title_style))
    story.append(Paragraph("Dossier membre & écolage", ParagraphStyle(
        'Sub', parent=body, alignment=TA_CENTER, fontSize=11, textColor=GRAY
    )))
    story.append(Spacer(1, 4 * mm))
    story.append(HRFlowable(width="100%", thickness=2, color=PRIMARY))
    story.append(Spacer(1, 6 * mm))

    identity_data = [
        [Paragraph("<b>N° Membre</b>", body), _safe(member.member_number or f"TMP-{member.pk}")],
        [Paragraph("<b>Nom complet</b>", body), f"{member.first_name} {member.last_name}"],
        [Paragraph("<b>Email</b>", body), _safe(member.email)],
        [Paragraph("<b>Téléphone</b>", body), _safe(member.phone)],
        [Paragraph("<b>Date de naissance</b>", body),
         member.date_of_birth.strftime("%d/%m/%Y") if member.date_of_birth else "—"],
        [Paragraph("<b>Âge</b>", body), f"{member.age} ans" if member.age is not None else "—"],
        [Paragraph("<b>N° CIN</b>", body),
         _safe(member.cin) if not member.is_minor else (member.cin or "Mineur — non requis")],
        [Paragraph("<b>Genre</b>", body), member.get_gender_display() or "—"],
        [Paragraph("<b>Adresse</b>", body), _safe(member.address)],
        [Paragraph("<b>Ville</b>", body), _safe(member.city)],
        [Paragraph("<b>Club</b>", body), _safe(member.club)],
        [Paragraph("<b>Statut</b>", body), member.get_status_display()],
        [Paragraph("<b>Date d'inscription</b>", body),
         member.registration_date.strftime("%d/%m/%Y %H:%M") if member.registration_date else "—"],
        [Paragraph("<b>Date d'approbation</b>", body),
         member.approval_date.strftime("%d/%m/%Y") if member.approval_date else "—"],
    ]

    photo_flowable = None
    if member.photo:
        try:
            photo_flowable = Image(member.photo.path, width=35 * mm, height=45 * mm)
        except Exception:
            photo_flowable = None

    if photo_flowable:
        left = Table(identity_data, colWidths=[45 * mm, 95 * mm])
        left.setStyle(TableStyle([
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('TEXTCOLOR', (0, 0), (0, -1), GRAY),
        ]))
        row = Table([[left, photo_flowable]], colWidths=[145 * mm, 40 * mm])
        row.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP')]))
        story.append(row)
    else:
        t = Table(identity_data, colWidths=[50 * mm, 120 * mm])
        t.setStyle(TableStyle([
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('TEXTCOLOR', (0, 0), (0, -1), GRAY),
        ]))
        story.append(t)

    story.append(Paragraph("Écolage / Cotisation", h2))
    story.append(HRFlowable(width="100%", thickness=1, color=PRIMARY))
    fee_data = [
        [Paragraph("<b>Écolage payé</b>", body), "OUI ✓" if member.fee_paid else "NON ✗"],
        [Paragraph("<b>Montant</b>", body), f"{member.fee_amount} Ar" if member.fee_amount else "—"],
        [Paragraph("<b>Période</b>", body), _safe(member.fee_period)],
        [Paragraph("<b>Dernier paiement</b>", body),
         member.last_payment_date.strftime("%d/%m/%Y") if member.last_payment_date else "—"],
    ]
    tf = Table(fee_data, colWidths=[50 * mm, 120 * mm])
    tf.setStyle(TableStyle([
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(tf)

    payments = list(member.payments.all()[:15])
    if payments:
        story.append(Paragraph("Historique des paiements", h2))
        rows = [[Paragraph("<b>Date</b>", body), Paragraph("<b>Montant</b>", body),
                 Paragraph("<b>Période</b>", body), Paragraph("<b>Mode</b>", body)]]
        for p in payments:
            rows.append([
                p.payment_date.strftime("%d/%m/%Y"),
                f"{p.amount} Ar",
                _safe(p.period),
                _safe(p.method),
            ])
        tp = Table(rows, colWidths=[35 * mm, 35 * mm, 55 * mm, 45 * mm])
        tp.setStyle(TableStyle([
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
            ('TEXTCOLOR', (0, 0), (-1, 0), WHITE),
            ('GRID', (0, 0), (-1, -1), 0.4, colors.Color(0.8, 0.8, 0.85)),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))
        story.append(tp)

    story.append(Paragraph("Contact d'urgence", h2))
    story.append(Paragraph(
        f"{_safe(member.emergency_contact)} — {_safe(member.emergency_phone)}", body
    ))
    if member.notes:
        story.append(Paragraph("Notes admin", h2))
        story.append(Paragraph(_safe(member.notes), body))

    story.append(Spacer(1, 15 * mm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=GRAY))
    story.append(Paragraph(
        f"Document généré le {date.today().strftime('%d/%m/%Y')} — MMA Academy Madagascar",
        small
    ))
    doc.build(story)
    buffer.seek(0)
    return buffer


def _draw_rounded_rect(c, x, y, w, h, r, fill=True, stroke=False):
    c.roundRect(x, y, w, h, r, fill=1 if fill else 0, stroke=1 if stroke else 0)



def _draw_badge_card(c, x, y, w, h, *, title, full_name, line1, line2, line3, line4,
                     role_label, role_color, photo_path=None, footer_text="MMA ACADEMY"):
    """Carte badge professionnelle — fond tout blanc, texte sombre, accents rouge."""
    # Soft shadow
    c.setFillColor(colors.Color(0, 0, 0, alpha=0.08))
    c.roundRect(x + 0.7 * mm, y - 0.7 * mm, w, h, 3 * mm, fill=1, stroke=0)

    # White card body
    c.setFillColor(WHITE)
    c.setStrokeColor(colors.Color(0.82, 0.82, 0.86))
    c.setLineWidth(1)
    c.roundRect(x, y, w, h, 3 * mm, fill=1, stroke=1)

    # Top accent bar (thin red)
    c.setFillColor(PRIMARY)
    c.rect(x, y + h - 2.2 * mm, w, 2.2 * mm, fill=1, stroke=0)
    # top corners fill
    c.rect(x, y + h - 3 * mm, w, 1.5 * mm, fill=1, stroke=0)

    # Brand header line
    c.setFillColor(PRIMARY)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(x + 3.5 * mm, y + h - 8 * mm, "MMA ACADEMY")
    c.setFont("Helvetica", 6)
    c.setFillColor(GRAY)
    c.drawRightString(x + w - 3.5 * mm, y + h - 8 * mm, "MADAGASCAR")
    c.setFont("Helvetica", 5.5)
    c.setFillColor(PRIMARY)
    c.drawString(x + 3.5 * mm, y + h - 11.5 * mm, title)

    # Divider under header
    c.setStrokeColor(colors.Color(0.90, 0.90, 0.92))
    c.setLineWidth(0.5)
    c.line(x + 3 * mm, y + h - 13.5 * mm, x + w - 3 * mm, y + h - 13.5 * mm)

    # Photo area
    px, py = x + 3.5 * mm, y + 12 * mm
    pw, ph = 24 * mm, 28 * mm
    c.setFillColor(colors.Color(0.96, 0.96, 0.97))
    c.setStrokeColor(colors.Color(0.80, 0.80, 0.84))
    c.setLineWidth(0.7)
    c.roundRect(px, py, pw, ph, 2 * mm, fill=1, stroke=1)

    if photo_path:
        try:
            c.drawImage(
                photo_path, px + 0.6 * mm, py + 0.6 * mm,
                width=pw - 1.2 * mm, height=ph - 1.2 * mm,
                preserveAspectRatio=True, mask='auto', anchor='c'
            )
        except Exception:
            c.setFillColor(GRAY)
            c.setFont("Helvetica", 7)
            c.drawCentredString(px + pw / 2, py + ph / 2 - 2, "PHOTO")
    else:
        c.setFillColor(GRAY)
        c.setFont("Helvetica", 7)
        c.drawCentredString(px + pw / 2, py + ph / 2 - 2, "PHOTO")

    # Text block
    tx = x + 30 * mm
    c.setFillColor(DARK)
    c.setFont("Helvetica-Bold", 10)
    name = full_name if len(full_name) <= 22 else full_name[:21] + "..."
    c.drawString(tx, y + h - 19 * mm, name)

    c.setFont("Helvetica", 7)
    c.setFillColor(GRAY)
    yy = y + h - 24 * mm
    for line in (line1, line2, line3, line4):
        if line:
            c.drawString(tx, yy, line[:36])
            yy -= 4.2 * mm

    # Role chip
    c.setFillColor(role_color)
    chip_w = 30 * mm
    c.roundRect(tx, y + 4.5 * mm, chip_w, 5.5 * mm, 1.8 * mm, fill=1, stroke=0)
    c.setFillColor(WHITE)
    c.setFont("Helvetica-Bold", 6)
    c.drawCentredString(tx + chip_w / 2, y + 6.2 * mm, role_label.upper())

    # Bottom red accent line
    c.setFillColor(PRIMARY)
    c.rect(x, y, w, 2 * mm, fill=1, stroke=0)


def _season_months(ref_date=None):
    """Saison sportive : septembre année N → août année N+1."""
    ref = ref_date or date.today()
    if ref.month >= 9:
        start_year = ref.year
    else:
        start_year = ref.year - 1
    end_year = start_year + 1
    # (month_number, label, year)
    months = []
    for m, lab in [
        (9, "SEP"), (10, "OCT"), (11, "NOV"), (12, "DEC"),
        (1, "JAN"), (2, "FEV"), (3, "MAR"), (4, "AVR"),
        (5, "MAI"), (6, "JUN"), (7, "JUL"), (8, "AOU"),
    ]:
        y = start_year if m >= 9 else end_year
        months.append((m, lab, y))
    return start_year, end_year, months


def _draw_ecolage_calendar(c, x, y, w, h, member, year=None):
    """Verso badge : calendrier saison Sep→Aoû pour tampon écolage."""
    start_year, end_year, months = _season_months()
    # Force saison 2026-2027 si on est encore avant sep 2026? User asked Sep 2026 - Aug 2027
    # Always use current season logic; if today is Oct 2026, season is 2026-2027

    c.setFillColor(colors.Color(0.98, 0.98, 0.99))
    c.setStrokeColor(PRIMARY)
    c.setLineWidth(1.2)
    c.roundRect(x, y, w, h, 3 * mm, fill=1, stroke=1)

    c.setFillColor(PRIMARY)
    c.roundRect(x, y + h - 10 * mm, w, 10 * mm, 3 * mm, fill=1, stroke=0)
    c.rect(x, y + h - 10 * mm, w, 4 * mm, fill=1, stroke=0)
    c.setFillColor(WHITE)
    c.setFont("Helvetica-Bold", 7)
    c.drawCentredString(x + w / 2, y + h - 4.5 * mm, "CALENDRIER ECOLAGE")
    c.setFont("Helvetica", 5)
    c.drawCentredString(
        x + w / 2, y + h - 8.2 * mm,
        "Saison %s — %s (Sep → Aou)" % (start_year, end_year)
    )

    c.setFillColor(DARK)
    c.setFont("Helvetica-Bold", 6.5)
    name = "%s %s" % (member.first_name, member.last_name)
    if len(name) > 28:
        name = name[:27] + "..."
    c.drawString(x + 3 * mm, y + h - 14 * mm, name)
    c.setFont("Helvetica", 5.5)
    c.setFillColor(GRAY)
    c.drawString(x + 3 * mm, y + h - 17.5 * mm, "N° %s  |  %s" % (_safe(member.member_number), _safe(member.club)))

    paid_months = set()  # (year, month)
    try:
        for pay in member.payments.all():
            if pay.payment_date:
                paid_months.add((pay.payment_date.year, pay.payment_date.month))
    except Exception:
        pass

    cols, rows = 4, 3
    margin = 3 * mm
    top = y + h - 20 * mm
    grid_h = h - 28 * mm
    cell_w = (w - 2 * margin) / cols
    cell_h = grid_h / rows

    for i, (mnum, mlabel, myear) in enumerate(months):
        col = i % cols
        row = i // cols
        cx = x + margin + col * cell_w
        cy = top - (row + 1) * cell_h
        paid = (myear, mnum) in paid_months
        if paid:
            c.setFillColor(colors.Color(0.85, 0.96, 0.90))
            c.setStrokeColor(colors.Color(0.06, 0.65, 0.45))
        else:
            c.setFillColor(WHITE)
            c.setStrokeColor(colors.Color(0.75, 0.75, 0.80))
        c.setLineWidth(0.6)
        c.roundRect(cx + 0.8 * mm, cy + 0.8 * mm, cell_w - 1.6 * mm, cell_h - 1.6 * mm, 1.5 * mm, fill=1, stroke=1)
        c.setFillColor(DARK)
        c.setFont("Helvetica-Bold", 6)
        c.drawCentredString(cx + cell_w / 2, cy + cell_h - 4.5 * mm, mlabel)
        c.setFont("Helvetica", 4)
        c.setFillColor(GRAY)
        c.drawCentredString(cx + cell_w / 2, cy + cell_h - 7.5 * mm, str(myear))
        if paid:
            c.setFillColor(colors.Color(0.06, 0.55, 0.40))
            c.setFont("Helvetica-Bold", 6)
            c.drawCentredString(cx + cell_w / 2, cy + 2.8 * mm, "PAYE")
        else:
            c.setStrokeColor(colors.Color(0.70, 0.70, 0.75))
            c.setLineWidth(0.5)
            c.circle(cx + cell_w / 2, cy + 3.5 * mm, 1.8 * mm, fill=0, stroke=1)
            c.setFillColor(GRAY)
            c.setFont("Helvetica", 3.5)
            c.drawCentredString(cx + cell_w / 2, cy + 1.0 * mm, "tampon")

    c.setFillColor(GRAY)
    c.setFont("Helvetica", 4.5)
    c.drawCentredString(x + w / 2, y + 2.5 * mm, "L'admin tamponne chaque mois paye")


def generate_member_badge_pdf(member):
    """Badge membre : recto identite + verso calendrier ecolage a tamponner. Admin only."""
    member.ensure_member_number()
    buffer = BytesIO()
    width_a4, height_a4 = A4
    c = canvas.Canvas(buffer, pagesize=A4)

    badge_w, badge_h = 90 * mm, 56 * mm
    photo = None
    if member.photo:
        try:
            photo = member.photo.path
        except Exception:
            photo = None

    full = "%s %s" % (member.first_name, member.last_name)
    role_color = colors.Color(0.06, 0.72, 0.50) if member.status == 'approved' else colors.Color(0.96, 0.62, 0.04)
    role = member.get_status_display()
    cin_txt = member.cin if member.cin else ('Mineur' if member.is_minor else '—')
    lines = {
        'line1': "N° %s" % _safe(member.member_number),
        'line2': "Club : %s" % _safe(member.club),
        'line3': "CIN : %s" % cin_txt,
        'line4': "Ne(e) : %s" % member.date_of_birth.strftime('%d/%m/%Y') if member.date_of_birth else "",
    }

    c.setFont("Helvetica-Bold", 13)
    c.setFillColor(DARK)
    c.drawCentredString(width_a4 / 2, height_a4 - 15 * mm, "BADGE MEMBRE — MMA ACADEMY")
    c.setFont("Helvetica", 8)
    c.setFillColor(GRAY)
    c.drawCentredString(
        width_a4 / 2, height_a4 - 20 * mm,
        "Recto = identite  |  Verso = calendrier ecolage (tampon admin)  |  Reserve a l'administration"
    )

    bx1 = 15 * mm
    by = height_a4 / 2 - 5 * mm
    c.setFont("Helvetica-Bold", 8)
    c.setFillColor(PRIMARY)
    c.drawCentredString(bx1 + badge_w / 2, by + badge_h + 4 * mm, "RECTO — Identite")
    _draw_badge_card(
        c, bx1, by, badge_w, badge_h,
        title="CARTE MEMBRE",
        full_name=full,
        line1=lines['line1'],
        line2=lines['line2'],
        line3=lines['line3'],
        line4=lines['line4'],
        role_label=role,
        role_color=role_color,
        photo_path=photo,
    )

    bx2 = width_a4 - 15 * mm - badge_w
    c.setFont("Helvetica-Bold", 8)
    c.setFillColor(PRIMARY)
    c.drawCentredString(bx2 + badge_w / 2, by + badge_h + 4 * mm, "VERSO — Ecolage")
    _draw_ecolage_calendar(c, bx2, by, badge_w, badge_h, member)

    c.setFont("Helvetica", 8)
    c.setFillColor(DARK)
    c.drawString(15 * mm, by - 12 * mm, "Mode d'emploi :")
    c.setFillColor(GRAY)
    c.drawString(15 * mm, by - 17 * mm, "1. Imprimer  ·  2. Decouper recto + verso  ·  3. Coller dos a dos  ·  4. Plastifier")
    c.drawString(15 * mm, by - 22 * mm, "5. Chaque mois, l'administrateur tamponne la case du mois paye sur le verso.")

    c.showPage()
    c.setFont("Helvetica-Bold", 12)
    c.setFillColor(DARK)
    c.drawCentredString(width_a4 / 2, height_a4 - 15 * mm, "Planche RECTO — 2 badges membres")
    for py in [height_a4 - 28 * mm - badge_h, height_a4 - 38 * mm - 2 * badge_h]:
        _draw_badge_card(
            c, (width_a4 - badge_w) / 2, py, badge_w, badge_h,
            title="CARTE MEMBRE",
            full_name=full,
            line1=lines['line1'],
            line2=lines['line2'],
            line3=lines['line3'],
            line4=lines['line4'],
            role_label=role,
            role_color=role_color,
            photo_path=photo,
        )

    c.showPage()
    c.setFont("Helvetica-Bold", 12)
    c.setFillColor(DARK)
    c.drawCentredString(width_a4 / 2, height_a4 - 15 * mm, "Planche VERSO — 2 calendriers ecolage (a tamponner)")
    for py in [height_a4 - 28 * mm - badge_h, height_a4 - 38 * mm - 2 * badge_h]:
        _draw_ecolage_calendar(c, (width_a4 - badge_w) / 2, py, badge_w, badge_h, member)

    c.setFont("Helvetica", 8)
    c.setFillColor(GRAY)
    c.drawCentredString(
        width_a4 / 2, 12 * mm,
        "Document admin uniquement — %s — MMA Academy Madagascar" % date.today().strftime('%d/%m/%Y')
    )
    c.save()
    buffer.seek(0)
    return buffer


def generate_coach_badge_pdf(coach):
    """Badge instructeur / coach pro, imprimable."""
    buffer = BytesIO()
    width_a4, height_a4 = A4
    c = canvas.Canvas(buffer, pagesize=A4)

    badge_w, badge_h = 90 * mm, 56 * mm
    photo = None
    if coach.photo:
        try:
            photo = coach.photo.path
        except Exception:
            photo = None

    full = coach.full_name
    lines = {
        'line1': f"Discipline : {', '.join(c.name for c in coach.clubs.all()) or _safe(coach.club)}",
        'line2': f"Spécialité : {_safe(coach.specialty)}",
        'line3': f"Grade : {_safe(coach.grade)}",
        'line4': f"Exp. : {coach.years_experience} ans" if coach.years_experience else "",
    }

    c.setFont("Helvetica-Bold", 14)
    c.setFillColor(DARK)
    c.drawCentredString(width_a4 / 2, height_a4 - 20 * mm, "BADGE INSTRUCTEUR — MMA ACADEMY")
    c.setFont("Helvetica", 9)
    c.setFillColor(GRAY)
    c.drawCentredString(width_a4 / 2, height_a4 - 26 * mm, "À découper et plastifier — format carte d'identité")

    bx = (width_a4 - badge_w) / 2
    by = height_a4 / 2 - 5 * mm
    _draw_badge_card(
        c, bx, by, badge_w, badge_h,
        title="CARTE INSTRUCTEUR",
        full_name=full,
        line1=lines['line1'],
        line2=lines['line2'],
        line3=lines['line3'],
        line4=lines['line4'],
        role_label="COACH",
        role_color=GOLD,
        photo_path=photo,
        footer_text="INSTRUCTEUR",
    )

    c.setStrokeColor(GRAY)
    c.setDash(3, 2)
    c.setLineWidth(0.4)
    c.rect(bx - 2 * mm, by - 2 * mm, badge_w + 4 * mm, badge_h + 4 * mm, fill=0, stroke=1)
    c.setDash()
    c.setFont("Helvetica", 8)
    c.setFillColor(GRAY)
    c.drawCentredString(width_a4 / 2, by - 10 * mm, "···· Ligne de découpe ····")

    # Planche 2 exemplaires
    c.showPage()
    c.setFont("Helvetica-Bold", 12)
    c.setFillColor(DARK)
    c.drawCentredString(width_a4 / 2, height_a4 - 18 * mm, "Planche d'impression — 2 badges instructeurs")

    for (px, py) in [
        ((width_a4 - badge_w) / 2, height_a4 - 30 * mm - badge_h),
        ((width_a4 - badge_w) / 2, height_a4 - 40 * mm - 2 * badge_h),
    ]:
        _draw_badge_card(
            c, px, py, badge_w, badge_h,
            title="CARTE INSTRUCTEUR",
            full_name=full,
            line1=lines['line1'],
            line2=lines['line2'],
            line3=lines['line3'],
            line4=lines['line4'],
            role_label="COACH",
            role_color=GOLD,
            photo_path=photo,
            footer_text="INSTRUCTEUR",
        )

    c.setFont("Helvetica", 8)
    c.setFillColor(GRAY)
    c.drawCentredString(
        width_a4 / 2, 15 * mm,
        f"Généré le {date.today().strftime('%d/%m/%Y')} — MMA Academy Madagascar"
    )
    c.save()
    buffer.seek(0)
    return buffer
