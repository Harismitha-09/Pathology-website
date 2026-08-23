"""
Script to generate sample_pathology_reference.pdf using ReportLab.
Contains educational reference data for CBC, LFT, KFT, Thyroid, Lipid, Blood Glucose, and Specimen Collection.
"""

import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

def generate_pdf(output_paths):
    for p in output_paths:
        os.makedirs(os.path.dirname(p), exist_ok=True)

    target_path = output_paths[0]
    doc = SimpleDocTemplate(
        target_path,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    # Custom styles
    primary_color = colors.HexColor("#0284c7")
    secondary_color = colors.HexColor("#0f172a")
    text_dark = colors.HexColor("#1e293b")
    light_bg = colors.HexColor("#f8fafc")
    border_color = colors.HexColor("#cbd5e1")
    accent_emerald = colors.HexColor("#10b981")
    accent_purple = colors.HexColor("#7c3aed")

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=secondary_color,
        spaceAfter=4
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=primary_color,
        spaceAfter=14
    )

    h1_style = ParagraphStyle(
        'Heading1_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=secondary_color,
        spaceBefore=12,
        spaceAfter=6
    )

    h2_style = ParagraphStyle(
        'Heading2_Custom',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10.5,
        leading=13,
        textColor=primary_color,
        spaceBefore=8,
        spaceAfter=4
    )

    body_style = ParagraphStyle(
        'Body_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=text_dark,
        spaceAfter=6
    )

    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10,
        textColor=colors.white
    )

    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.5,
        leading=9.5,
        textColor=text_dark
    )

    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.5,
        leading=9.5,
        textColor=secondary_color
    )

    disclaimer_style = ParagraphStyle(
        'Disclaimer',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor("#64748b"),
        spaceBefore=10
    )

    elements = []

    # 1. HEADER / TITLE
    elements.append(Paragraph("APEXPATH CLINICAL PATHOLOGY REFERENCE GUIDE", title_style))
    elements.append(Paragraph("Educational Diagnostic Compendium: CBC, LFT, KFT, Thyroid, Lipids, Diabetes & Specimen Handling", subtitle_style))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=primary_color, spaceBefore=2, spaceAfter=10))

    # SECTION 1: COMPLETE BLOOD COUNT (CBC)
    elements.append(Paragraph("1. Complete Blood Count (CBC) & Hematology Reference", h1_style))
    elements.append(Paragraph(
        "The Complete Blood Count (CBC) evaluates cellular blood elements including erythrocytes (RBCs), leukocytes (WBCs), and platelets. "
        "It is the first-line screening panel for anemia, systemic infection, acute leukemia, and coagulopathies.",
        body_style
    ))

    cbc_table_data = [
        [Paragraph("Parameter", table_header_style), Paragraph("Male Range", table_header_style), Paragraph("Female Range", table_header_style), Paragraph("Units", table_header_style), Paragraph("Clinical Implications", table_header_style)],
        [Paragraph("Hemoglobin (Hb)", table_cell_bold), Paragraph("13.8 - 17.2", table_cell_style), Paragraph("12.0 - 15.5", table_cell_style), Paragraph("g/dL", table_cell_style), Paragraph("Low: Anemia, blood loss; High: Polycythemia, COPD", table_cell_style)],
        [Paragraph("Hematocrit (PCV)", table_cell_bold), Paragraph("40.7 - 50.3", table_cell_style), Paragraph("36.1 - 44.3", table_cell_style), Paragraph("%", table_cell_style), Paragraph("RBC volume fraction; elevated in dehydration", table_cell_style)],
        [Paragraph("Total RBC Count", table_cell_bold), Paragraph("4.7 - 6.1", table_cell_style), Paragraph("4.2 - 5.4", table_cell_style), Paragraph("mil/µL", table_cell_style), Paragraph("Low: Hemolysis, bone marrow hypoplasia", table_cell_style)],
        [Paragraph("MCV (Mean Cell Vol)", table_cell_bold), Paragraph("80 - 100", table_cell_style), Paragraph("80 - 100", table_cell_style), Paragraph("fL", table_cell_style), Paragraph("<80: Microcytic (Iron def); >100: Macrocytic (B12)", table_cell_style)],
        [Paragraph("Total WBC (TLC)", table_cell_bold), Paragraph("4,000 - 11,000", table_cell_style), Paragraph("4,000 - 11,000", table_cell_style), Paragraph("/µL", table_cell_style), Paragraph(">11k: Bacterial infection; <4k: Viral, marrow suppression", table_cell_style)],
        [Paragraph("Neutrophils", table_cell_bold), Paragraph("40 - 70", table_cell_style), Paragraph("40 - 70", table_cell_style), Paragraph("%", table_cell_style), Paragraph("Elevated in acute bacterial infections and stress", table_cell_style)],
        [Paragraph("Lymphocytes", table_cell_bold), Paragraph("20 - 40", table_cell_style), Paragraph("20 - 40", table_cell_style), Paragraph("%", table_cell_style), Paragraph("Elevated in viral infections (mono, hepatitis)", table_cell_style)],
        [Paragraph("Eosinophils", table_cell_bold), Paragraph("1 - 6", table_cell_style), Paragraph("1 - 6", table_cell_style), Paragraph("%", table_cell_style), Paragraph("Elevated in allergies, asthma, parasitic infections", table_cell_style)],
        [Paragraph("Platelets", table_cell_bold), Paragraph("1.5 - 4.5", table_cell_style), Paragraph("1.5 - 4.5", table_cell_style), Paragraph("Lakh/cumm", table_cell_style), Paragraph("<1.5: Thrombocytopenia (Dengue, ITP, sepsis)", table_cell_style)]
    ]

    t_cbc = Table(cbc_table_data, colWidths=[1.1*inch, 0.9*inch, 0.9*inch, 0.7*inch, 3.4*inch])
    t_cbc.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), secondary_color),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, light_bg]),
        ('GRID', (0, 0), (-1, -1), 0.5, border_color),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(t_cbc)
    elements.append(Spacer(1, 10))

    # SECTION 2: LIVER FUNCTION TESTS (LFT)
    elements.append(Paragraph("2. Liver Function Tests (LFT / Hepatic Panel)", h1_style))
    elements.append(Paragraph(
        "Hepatic panels assess hepatocellular integrity, excretory capacity, and synthetic function. "
        "Serum transaminases (ALT/AST) indicate cellular leakage, while Alkaline Phosphatase (ALP) and Bilirubin indicate biliary dynamics.",
        body_style
    ))

    lft_table_data = [
        [Paragraph("Parameter", table_header_style), Paragraph("Reference Range", table_header_style), Paragraph("Units", table_header_style), Paragraph("Diagnostic Significance", table_header_style)],
        [Paragraph("Total Bilirubin", table_cell_bold), Paragraph("0.2 - 1.2", table_cell_style), Paragraph("mg/dL", table_cell_style), Paragraph("Jaundice threshold > 2.5 mg/dL; evaluated with direct/indirect fractions", table_cell_style)],
        [Paragraph("Direct (Conjugated) Bilirubin", table_cell_bold), Paragraph("0.0 - 0.3", table_cell_style), Paragraph("mg/dL", table_cell_style), Paragraph("Elevated in cholestasis, extrahepatic biliary obstruction", table_cell_style)],
        [Paragraph("SGPT / ALT", table_cell_bold), Paragraph("7 - 56", table_cell_style), Paragraph("U/L", table_cell_style), Paragraph("Specific marker of liver parenchymal necrosis, acute viral hepatitis", table_cell_style)],
        [Paragraph("SGOT / AST", table_cell_bold), Paragraph("10 - 40", table_cell_style), Paragraph("U/L", table_cell_style), Paragraph("AST > ALT (De Ritis ratio > 2.0) indicates alcoholic liver disease", table_cell_style)],
        [Paragraph("Alkaline Phosphatase (ALP)", table_cell_bold), Paragraph("44 - 147", table_cell_style), Paragraph("U/L", table_cell_style), Paragraph("Elevated in biliary obstruction, bone disease, and pediatric growth", table_cell_style)],
        [Paragraph("Serum Albumin", table_cell_bold), Paragraph("3.5 - 5.2", table_cell_style), Paragraph("g/dL", table_cell_style), Paragraph("Key indicator of chronic hepatic synthetic reserve and oncotic pressure", table_cell_style)]
    ]

    t_lft = Table(lft_table_data, colWidths=[1.5*inch, 1.2*inch, 0.7*inch, 3.6*inch])
    t_lft.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), primary_color),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, light_bg]),
        ('GRID', (0, 0), (-1, -1), 0.5, border_color),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(t_lft)
    elements.append(Spacer(1, 10))

    # SECTION 3: KIDNEY / RENAL FUNCTION TESTS (KFT)
    elements.append(Paragraph("3. Renal / Kidney Function Profile (KFT / RFT)", h1_style))
    elements.append(Paragraph(
        "Renal function tests measure glomerular filtration capacity and electrolyte homeostasis. "
        "Serum creatinine is the primary indicator of Glomerular Filtration Rate (GFR).",
        body_style
    ))

    kft_table_data = [
        [Paragraph("Parameter", table_header_style), Paragraph("Reference Range", table_header_style), Paragraph("Units", table_header_style), Paragraph("Clinical Notes", table_header_style)],
        [Paragraph("Serum Creatinine", table_cell_bold), Paragraph("0.7 - 1.3 (M) / 0.6 - 1.1 (F)", table_cell_style), Paragraph("mg/dL", table_cell_style), Paragraph("Muscle metabolite; inversely correlates with renal clearance rate", table_cell_style)],
        [Paragraph("Blood Urea Nitrogen (BUN)", table_cell_bold), Paragraph("7.0 - 20.0", table_cell_style), Paragraph("mg/dL", table_cell_style), Paragraph("BUN/Creatinine > 20:1 indicates prerenal azotemia / dehydration", table_cell_style)],
        [Paragraph("Serum Uric Acid", table_cell_bold), Paragraph("3.5 - 7.2", table_cell_style), Paragraph("mg/dL", table_cell_style), Paragraph("Elevated in gout, hyperuricemia, renal insufficiency, tumor lysis", table_cell_style)],
        [Paragraph("Serum Sodium (Na+)", table_cell_bold), Paragraph("136 - 145", table_cell_style), Paragraph("mmol/L", table_cell_style), Paragraph("Critical extracellular electrolyte; hyponatremia vs hypernatremia", table_cell_style)],
        [Paragraph("Serum Potassium (K+)", table_cell_bold), Paragraph("3.5 - 5.1", table_cell_style), Paragraph("mmol/L", table_cell_style), Paragraph("Critical cardiac rhythm stabilizer; avoid sample hemolysis to prevent false highs", table_cell_style)]
    ]

    t_kft = Table(kft_table_data, colWidths=[1.4*inch, 1.4*inch, 0.7*inch, 3.5*inch])
    t_kft.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0d9488")),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, light_bg]),
        ('GRID', (0, 0), (-1, -1), 0.5, border_color),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(t_kft)
    elements.append(Spacer(1, 10))

    # SECTION 4: THYROID & LIPID PROFILES
    elements.append(Paragraph("4. Thyroid Profile & Cardiovascular Lipid Panels", h1_style))
    
    thy_lip_data = [
        [Paragraph("Test Panel", table_header_style), Paragraph("Parameter", table_header_style), Paragraph("Optimal Reference Interval", table_header_style), Paragraph("Clinical Interpretation", table_header_style)],
        [Paragraph("Thyroid Profile", table_cell_bold), Paragraph("TSH (Thyrotropin)", table_cell_style), Paragraph("0.35 - 4.94 µIU/mL", table_cell_style), Paragraph("High: Hypothyroidism (Hashimoto's); Low: Hyperthyroidism (Graves')", table_cell_style)],
        [Paragraph("Thyroid Profile", table_cell_bold), Paragraph("Total T3 / Total T4", table_cell_style), Paragraph("80-200 ng/dL / 4.8-11.6 µg/dL", table_cell_style), Paragraph("Active thyroid metabolic hormones; morning collection preferred", table_cell_style)],
        [Paragraph("Lipid Profile", table_cell_bold), Paragraph("Total Cholesterol", table_cell_style), Paragraph("< 200 mg/dL (Desirable)", table_cell_style), Paragraph("Borderline: 200-239; High >= 240 mg/dL", table_cell_style)],
        [Paragraph("Lipid Profile", table_cell_bold), Paragraph("HDL (Good Cholesterol)", table_cell_style), Paragraph(">= 50 (F) / >= 40 (M) mg/dL", table_cell_style), Paragraph("Cardioprotective reverse cholesterol carrier; optimal >= 60", table_cell_style)],
        [Paragraph("Lipid Profile", table_cell_bold), Paragraph("LDL (Bad Cholesterol)", table_cell_style), Paragraph("< 100 mg/dL (Optimal)", table_cell_style), Paragraph("Primary atherogenic lipoprotein; 10-12 hrs fasting required", table_cell_style)],
        [Paragraph("Lipid Profile", table_cell_bold), Paragraph("Triglycerides", table_cell_style), Paragraph("< 150 mg/dL (Normal)", table_cell_style), Paragraph("High >= 200 mg/dL; Severe (>500) risks acute pancreatitis", table_cell_style)],
        [Paragraph("Diabetes Panel", table_cell_bold), Paragraph("Fasting Glucose (FBS)", table_cell_style), Paragraph("70 - 99 mg/dL", table_cell_style), Paragraph("Prediabetes: 100-125; Diabetes: >= 126 mg/dL (8 hrs fasting)", table_cell_style)],
        [Paragraph("Diabetes Panel", table_cell_bold), Paragraph("HbA1c (Glycated Hb)", table_cell_style), Paragraph("< 5.7 % (Normal)", table_cell_style), Paragraph("Prediabetes: 5.7 - 6.4%; Diabetes: >= 6.5% (3-month average)", table_cell_style)]
    ]

    t_thy_lip = Table(thy_lip_data, colWidths=[1.1*inch, 1.4*inch, 1.6*inch, 2.9*inch])
    t_thy_lip.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), accent_purple),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, light_bg]),
        ('GRID', (0, 0), (-1, -1), 0.5, border_color),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(t_thy_lip)
    elements.append(Spacer(1, 10))

    # SECTION 5: PHLEBOTOMY & SPECIMEN TUBE GUIDE
    elements.append(Paragraph("5. Specimen Collection, Vacutainer Guide & Pre-Analytics", h1_style))
    
    tube_data = [
        [Paragraph("Tube Cap Color", table_header_style), Paragraph("Additive / Anticoagulant", table_header_style), Paragraph("Primary Lab Applications", table_header_style), Paragraph("Handling Guidelines", table_header_style)],
        [Paragraph("Lavender / Purple", table_cell_bold), Paragraph("K2 / K3 EDTA", table_cell_style), Paragraph("CBC, ESR, HbA1c, Blood Group, PCR", table_cell_style), Paragraph("Invert gently 8-10 times; do not freeze whole blood", table_cell_style)],
        [Paragraph("Gold / SST", table_cell_bold), Paragraph("Clot Activator + Gel Separator", table_cell_style), Paragraph("Biochemistry, LFT, KFT, Lipids, Thyroid", table_cell_style), Paragraph("Clot 30 mins; centrifuge 10 mins at 3000 RPM", table_cell_style)],
        [Paragraph("Grey Top", table_cell_bold), Paragraph("Sodium Fluoride / K-Oxalate", table_cell_style), Paragraph("Fasting & Postprandial Blood Glucose", table_cell_style), Paragraph("Inhibits glycolysis to preserve true blood sugar readings", table_cell_style)],
        [Paragraph("Light Blue", table_cell_bold), Paragraph("3.2% Sodium Citrate", table_cell_style), Paragraph("Coagulation, PT/INR, APTT, D-Dimer", table_cell_style), Paragraph("Exact 9:1 blood-to-anticoagulant ratio required", table_cell_style)]
    ]

    t_tube = Table(tube_data, colWidths=[1.1*inch, 1.7*inch, 2.0*inch, 2.2*inch])
    t_tube.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), secondary_color),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, light_bg]),
        ('GRID', (0, 0), (-1, -1), 0.5, border_color),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(t_tube)
    elements.append(Spacer(1, 8))

    elements.append(Paragraph(
        "* Medical Disclaimer: This reference document is compiled for educational and clinical laboratory reference purposes only. "
        "Diagnostic interpretations must always be correlated with patient history and evaluated by an accredited medical practitioner.",
        disclaimer_style
    ))

    # Build the document
    doc.build(elements)

    # Copy to all target paths
    import shutil
    for p in output_paths[1:]:
        shutil.copyfile(target_path, p)

    print(f"Sample reference PDF generated successfully at: {output_paths}")

if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.abspath(__file__))
    paths = [
        os.path.join(base_dir, "uploads", "sample_pathology_reference.pdf"),
        os.path.join(base_dir, "uploads", "reference_documents", "sample_pathology_reference.pdf"),
        os.path.join(base_dir, "documents", "sample_pathology_reference.pdf")
    ]
    generate_pdf(paths)
