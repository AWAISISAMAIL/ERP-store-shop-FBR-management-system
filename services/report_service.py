from sqlalchemy.orm import Session
from datetime import datetime
from models.sale import Sale
from models.product import Product
from models.batch import Batch
from models.expense import Expense
from models.employee import Employee
from models.user import User
from models.udhar import Udhar
from utils.pdf_excel import generate_pdf, generate_excel

class ReportService:
    def __init__(self, db: Session):
        self.db = db

    def _date_filter(self, query, model_date_field, start_date, end_date):
        if start_date:
            query = query.filter(model_date_field >= start_date)
        if end_date:
            query = query.filter(model_date_field <= end_date)
        return query

    def sales_report(self, start_date=None, end_date=None):
        query = self.db.query(Sale).filter(Sale.invoice_status == "active")
        query = self._date_filter(query, Sale.sale_date, start_date, end_date)
        sales = query.order_by(Sale.sale_date.desc()).all()
        headers = ["Invoice #", "Date", "Customer", "Total Amount"]
        rows = []
        total_amount = 0.0
        for s in sales:
            date_str = s.sale_date.strftime("%Y-%m-%d %H:%M")
            rows.append([s.invoice_number, date_str, s.customer_name or "", f"{float(s.total_amount):.2f}"])
            total_amount += float(s.total_amount)
        summary = {"Total Sales": len(sales), "Total Revenue": f"{total_amount:.2f}"}
        return headers, rows, summary

    def inventory_report(self, start_date=None, end_date=None):
        products = self.db.query(Product).filter(Product.deleted_at == None).all()
        headers = ["Product Name", "Category", "Batch", "Qty Remaining", "Buying Price", "Expiry Date"]
        rows = []
        for p in products:
            batches = self.db.query(Batch).filter(Batch.product_id == p.id, Batch.quantity_remaining > 0).all()
            for b in batches:
                rows.append([
                    p.name,
                    p.category.name if p.category else "",
                    b.batch_number,
                    str(b.quantity_remaining),
                    f"{float(b.buying_price):.2f}",
                    b.expiry_date.strftime("%Y-%m-%d") if b.expiry_date else ""
                ])
        summary = {"Total Products": len(products), "Total Batches with Stock": len(rows)}
        return headers, rows, summary

    def expenses_report(self, start_date=None, end_date=None):
        query = self.db.query(Expense)
        query = self._date_filter(query, Expense.date, start_date, end_date)
        expenses = query.order_by(Expense.date.desc()).all()
        headers = ["Date", "Category", "Amount", "Description"]
        rows = []
        total = 0.0
        for e in expenses:
            rows.append([e.date.strftime("%Y-%m-%d"), e.category, f"{float(e.amount):.2f}", e.description or ""])
            total += float(e.amount)
        summary = {"Total Expenses": len(expenses), "Total Amount": f"{total:.2f}"}
        return headers, rows, summary

    def employees_report(self, start_date=None, end_date=None):
        employees = self.db.query(Employee).join(User).all()   # all statuses
        headers = ["Name", "Username", "Phone", "Address", "Status", "Active"]
        rows = []
        for emp in employees:
            user = self.db.query(User).filter(User.id == emp.user_id).first()
            rows.append([
                user.full_name if user else "",
                user.username if user else "",
                emp.phone or "",
                emp.address or "",
                emp.status.value if emp.status else "",
                "Yes" if user and user.is_active else "No"
            ])
        summary = {"Total Employees": len(employees)}
        return headers, rows, summary

    def expiry_report(self, start_date=None, end_date=None):
        batches = self.db.query(Batch).filter(Batch.quantity_remaining > 0, Batch.expiry_date <= datetime.utcnow()).all()
        headers = ["Product Name", "Batch", "Expiry Date", "Qty Remaining", "Buying Price"]
        rows = []
        for b in batches:
            p = self.db.query(Product).filter(Product.id == b.product_id).first()
            rows.append([
                p.name if p else "",
                b.batch_number,
                b.expiry_date.strftime("%Y-%m-%d"),
                str(b.quantity_remaining),
                f"{float(b.buying_price):.2f}"
            ])
        summary = {"Total Expired/Expiring Batches": len(batches)}
        return headers, rows, summary

    def udhar_report(self, start_date=None, end_date=None):
        query = self.db.query(Udhar)
        query = self._date_filter(query, Udhar.date, start_date, end_date)
        udhar_list = query.order_by(Udhar.date.desc()).all()
        headers = ["Customer Name", "Amount", "Date", "Status", "Paid Date", "Notes"]
        rows = []
        total_pending = 0.0
        total_paid = 0.0
        for u in udhar_list:
            date_str = u.date.strftime("%Y-%m-%d %H:%M") if u.date else ""
            paid_str = u.paid_date.strftime("%Y-%m-%d") if u.paid_date else ""
            rows.append([u.customer_name, f"{u.amount:.2f}", date_str, u.status, paid_str, u.notes or ""])
            if u.status == "pending":
                total_pending += u.amount
            else:
                total_paid += u.amount
        summary = {
            "Total Udhar Entries": len(udhar_list),
            "Pending Amount": f"{total_pending:.2f}",
            "Recovered Amount": f"{total_paid:.2f}"
        }
        return headers, rows, summary

    def generate_report_file(self, report_type: str, start_date=None, end_date=None, export_format="pdf"):
        report_map = {
            "sales": self.sales_report,
            "inventory": self.inventory_report,
            "expenses": self.expenses_report,
            "employees": self.employees_report,
            "expiry": self.expiry_report,
            "udhar": self.udhar_report
        }
        if report_type not in report_map:
            raise ValueError(f"Invalid report type: {report_type}. Supported: {list(report_map.keys())}")

        headers, rows, summary = report_map[report_type](start_date, end_date)
        title = f"{report_type.capitalize()} Report"
        if export_format == "pdf":
            file_bytes = generate_pdf(title, headers, rows, summary, footer_note=True)
            media_type = "application/pdf"
            filename = f"{report_type}_report.pdf"
        elif export_format == "excel":
            file_bytes = generate_excel(title, headers, rows, summary)
            media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            filename = f"{report_type}_report.xlsx"
        else:
            raise ValueError("Export format must be 'pdf' or 'excel'")
        return file_bytes, media_type, filename