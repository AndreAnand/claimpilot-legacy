"""Generate the fictional customer's documents (French, as a real French insurer would have).

Output: customer-docs/
  - procedure_triage_sinistres_auto.docx   (the triage procedure: rules the copilot must follow)
  - convention_garages_agrees.pdf          (partner garage agreement: caps and SLAs)
  - formation_gestionnaires_2026.pptx      (training deck: process and KPIs)

These are the inputs of the Discover stage (see claimpilot-discovery).
"""
from __future__ import annotations

from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "customer-docs"

PROCEDURE = [
    ("h", "Procédure de pré-analyse (triage) des sinistres automobiles"),
    ("p", "Référence PRO-SIN-AUTO-004 - version 3.2 - Direction Indemnisation - Atlas Assurances (fictif)."),
    ("h2", "1. Objet"),
    ("p", ("Cette procédure décrit la pré-analyse d'un sinistre automobile déclaré, avant toute décision "
          "d'indemnisation. Le gestionnaire reste seul décisionnaire de la prise en charge.")),
    ("h2", "2. Délais"),
    ("p", ("La pré-analyse doit être réalisée sous 48 heures ouvrées après la déclaration. "
          "Un sinistre non pré-analysé après 5 jours ouvrés est signalé au responsable d'équipe.")),
    ("h2", "3. Vérification des garanties"),
    ("b", ("Formule TIERS : seule la responsabilité civile est couverte. Les dommages au véhicule de l'assuré "
          "ne sont pas pris en charge, sauf option BRIS_DE_GLACE pour les vitrages.")),
    ("b", "Formule TIERS_PLUS : couvre en plus le bris de glace, le vol, l'incendie et les catastrophes naturelles."),
    ("b", "Formule TOUS_RISQUES : couvre l'ensemble des dommages au véhicule, y compris collision et stationnement."),
    ("b", "La franchise contractuelle s'applique, sauf pour le bris de glace lorsque l'option BRIS_DE_GLACE est souscrite."),
    ("b", "Une police au statut RESILIEE à la date de survenance n'ouvre droit à aucune garantie."),
    ("h2", "4. Signaux de fraude"),
    ("p", ("Le score de fraude est calculé par l'entrepôt de données (tableau de bord BI). Les signaux sont : "
          "sinistre survenu moins de 30 jours après la date d'effet, au moins deux autres sinistres sur 12 mois, "
          "déclaration tardive (plus de 30 jours), montant estimé supérieur au 90e centile du type de sinistre.")),
    ("p", ("Si le score est supérieur ou égal à 50, le dossier est transmis à la cellule anti-fraude avant toute "
          "autre action. Le gestionnaire ne contacte pas l'assuré au sujet de la suspicion.")),
    ("h2", "5. Expertise"),
    ("p", ("Une expertise est obligatoire si le montant estimé dépasse 3 000 EUR, ou pour tout sinistre de type VOL "
          "ou INCENDIE. En dessous, le devis d'un garage agréé suffit.")),
    ("h2", "6. Contenu de la note de pré-analyse"),
    ("b", "Résumé du sinistre (date, type, circonstances, montant estimé)."),
    ("b", "Vérification des garanties et franchise applicable."),
    ("b", "Historique et signaux de fraude, avec le score."),
    ("b", "Fourchette de coût attendue (référentiel de réparation par type et ville)."),
    ("b", "Prochaine étape recommandée : expertise, devis garage agréé, cellule anti-fraude, ou demande de pièces."),
    ("b", "Sources consultées (numéros de sinistre, police, documents)."),
    ("h2", "7. Données personnelles"),
    ("p", ("Les coordonnées bancaires (IBAN) ne doivent jamais figurer dans une note de pré-analyse. "
          "Seules les données nécessaires à l'analyse sont utilisées (minimisation RGPD).")),
]


def build_docx() -> Path:
    from docx import Document
    d = Document()
    for kind, txt in PROCEDURE:
        if kind == "h":
            d.add_heading(txt, level=0)
        elif kind == "h2":
            d.add_heading(txt, level=1)
        elif kind == "b":
            d.add_paragraph(txt, style="List Bullet")
        else:
            d.add_paragraph(txt)
    t = d.add_table(rows=1, cols=3)
    t.style = "Table Grid"
    t.rows[0].cells[0].text, t.rows[0].cells[1].text, t.rows[0].cells[2].text = "Formule", "Franchise (EUR)", "Bris de glace"
    for f, fr, bg in [("TIERS", "0", "Option"), ("TIERS_PLUS", "300", "Inclus"), ("TOUS_RISQUES", "450", "Inclus")]:
        r = t.add_row().cells
        r[0].text, r[1].text, r[2].text = f, fr, bg
    p = OUT / "procedure_triage_sinistres_auto.docx"
    d.save(p)
    return p


def build_pdf() -> Path:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table

    p = OUT / "convention_garages_agrees.pdf"
    s = getSampleStyleSheet()
    story = [Paragraph("Convention Garages Agréés - Atlas Assurances (fictif)", s["Title"]),
             Paragraph("Article 1 - Tiers payant : le garage agréé est réglé directement par l'assureur.", s["Normal"]),
             Paragraph("Article 2 - Plafond de taux horaire : 85 EUR TTC en Île-de-France, 78 EUR TTC ailleurs.", s["Normal"]),
             Paragraph("Article 3 - Délai de remise du devis : 24 heures après dépôt du véhicule.", s["Normal"]),
             Paragraph("Article 4 - Véhicule de remplacement fourni si l'option VEHICULE_REMPLACEMENT est souscrite.",
                       s["Normal"]), Spacer(1, 12),
             Table([["Indicateur", "Objectif"], ["Délai devis", "24 h"], ["Taux de reprise", "< 3 %"],
                    ["Satisfaction client", ">= 4,2 / 5"]])]
    SimpleDocTemplate(str(p), pagesize=A4).build(story)
    return p


def build_pptx() -> Path:
    from pptx import Presentation
    prs = Presentation()
    slides = [("Formation gestionnaires 2026", "Pré-analyse des sinistres automobiles"),
              ("Le constat", ("Temps moyen de pré-analyse : 40 minutes\n5 applications consultées\n"
                             "Objectif 2027 : moins de 10 minutes")),
              ("Les étapes", ("1. Lire la déclaration et les pièces\n2. Vérifier la police dans SinistraNet\n"
                             "3. Consulter l'historique et le score de fraude (BI)\n4. Estimer le coût\n"
                             "5. Rédiger la note et recommander la suite")),
              ("Les pièges", ("Score de fraude >= 50 : cellule anti-fraude d'abord\nJamais d'IBAN dans la note\n"
                             "Le gestionnaire décide, pas l'outil"))]
    for title, body in slides:
        sl = prs.slides.add_slide(prs.slide_layouts[1])
        sl.shapes.title.text = title
        sl.placeholders[1].text = body
    p = OUT / "formation_gestionnaires_2026.pptx"
    prs.save(p)
    return p


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for f in (build_docx(), build_pdf(), build_pptx()):
        print("wrote", f.relative_to(OUT.parent))
