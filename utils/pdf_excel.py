import io
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
from models.sale import Sale
from core.config import settings

def generate_pdf(title: str, headers: list, rows: list, summary: dict = None, footer_note: bool = False):
    """Generate report PDF (for internal reports). Footer note only for internal pages."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=15*mm, leftMargin=15*mm, topMargin=20*mm, bottomMargin=20*mm)
    elements = []
    styles = getSampleStyleSheet()

    title_style = styles['Title']
    elements.append(Paragraph(title, title_style))
    elements.append(Spacer(1, 6*mm))

    table_data = [headers] + rows
    t = Table(table_data)
    style = TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1a237e')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.whitesmoke, colors.white]),
    ])
    t.setStyle(style)
    elements.append(t)
    elements.append(Spacer(1, 6*mm))

    if summary:
        for key, value in summary.items():
            elements.append(Paragraph(f"<b>{key}:</b> {value}", styles['Normal']))
        elements.append(Spacer(1, 6*mm))

    if footer_note:
        footer_style = styles['Normal']
        footer_style.textColor = colors.gray
        elements.append(Spacer(1, 15*mm))
        elements.append(Paragraph("Designed & Maintained by Awais Ismail | Powered by Zenvora AI", footer_style))

    doc.build(elements)
    buffer.seek(0)
    return buffer.read()

def generate_excel(title: str, headers: list, rows: list, summary: dict = None):
    """Generate Excel workbook."""
    wb = Workbook()
    ws = wb.active
    ws.title = title[:30]
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))
    ws.cell(row=1, column=1, value=title).font = Font(size=14, bold=True, color='1a237e')
    ws.cell(row=1, column=1).alignment = Alignment(horizontal='center')
    for col_idx, header in enumerate(headers, start=1):
        cell = ws.cell(row=2, column=col_idx, value=header)
        cell.font = Font(bold=True, color='ffffff')
        cell.fill = PatternFill(start_color='1a237e', end_color='1a237e', fill_type='solid')
        cell.alignment = Alignment(horizontal='center')
    for row_idx, row in enumerate(rows, start=3):
        for col_idx, value in enumerate(row, start=1):
            ws.cell(row=row_idx, column=col_idx, value=value)
    if summary:
        next_row = 3 + len(rows) + 1
        for key, value in summary.items():
            ws.cell(row=next_row, column=1, value=key).font = Font(bold=True)
            ws.cell(row=next_row, column=2, value=value)
            next_row += 1
    for col_idx in range(1, len(headers) + 1):
        max_length = 0
        col_letter = get_column_letter(col_idx)
        for row in ws.iter_rows(min_col=col_idx, max_col=col_idx):
            for cell in row:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = min(max_length + 2, 40)
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer.read()

# ========= NEW FUNCTION =========
def generate_invoice_pdf(sale: Sale):
    """Generate a proper invoice/receipt PDF for a single sale."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=15*mm, leftMargin=15*mm, topMargin=20*mm, bottomMargin=20*mm)
    elements = []
    styles = getSampleStyleSheet()

    # Shop header
    shop_name = settings.SHOP_NAME
    shop_address = settings.SHOP_ADDRESS
    title_style = styles['Title']
    elements.append(Paragraph(f"<b>{shop_name}</b>", title_style))
    elements.append(Paragraph(shop_address, styles['Normal']))
    elements.append(Spacer(1, 10*mm))

    # Invoice details
    elements.append(Paragraph(f"Invoice #: {sale.invoice_number}", styles['Normal']))
    elements.append(Paragraph(f"Date: {sale.sale_date.strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
    if sale.customer_name:
        elements.append(Paragraph(f"Customer: {sale.customer_name}", styles['Normal']))
    elements.append(Spacer(1, 6*mm))

    # Items table
    headers = ["Product", "Batch", "Qty", "Price", "Total"]
    rows = []
    for item in sale.items:
        total = item.quantity * float(item.selling_price_snapshot)
        rows.append([
            item.product_name_snapshot,
            item.batch_number_snapshot,
            str(item.quantity),
            f"{float(item.selling_price_snapshot):.2f}",
            f"{total:.2f}"
        ])

    table_data = [headers] + rows
    t = Table(table_data)
    table_style = TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1a237e')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.whitesmoke, colors.white]),
    ])
    t.setStyle(table_style)
    elements.append(t)
    elements.append(Spacer(1, 6*mm))

    # Total
    elements.append(Paragraph(f"<b>Grand Total: PKR {float(sale.total_amount):.2f}</b>", styles['Normal']))

    doc.build(elements)
    buffer.seek(0)
    return buffer.read()