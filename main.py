import asyncio
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from sqlalchemy import event

from core.database import engine, Base
from core.config import settings as app_settings
from models.user import User
from models.employee import Employee
from models.category import Category
from models.product import Product
from models.batch import Batch
from models.sale import Sale
from models.sale_item import SaleItem
from models.sale_return import SaleReturn
from models.expense import Expense
from models.salary import Salary
from models.settings import Setting
from models.audit_log import AuditLog
from models.notification import Notification
from models.stock_movement import StockMovement
from models.expired_product import ExpiredProduct
from models.login_attempt import LoginAttempt
from models.udhar import Udhar, UdharPayment

from api.api_v1 import auth
from api.api_v1 import employees
from api.api_v1 import categories
from api.api_v1 import products
from api.api_v1 import sales
from api.api_v1 import returns
from api.api_v1 import settings as settings_router
from api.api_v1 import expenses
from api.api_v1 import salaries
from api.api_v1 import notifications
from api.api_v1 import reports
from api.api_v1 import udhar
from api.api_v1 import expired_products
from api.api_v1 import batches
from api.api_v1 import dashboard

from core.audit import after_insert_listener, before_update_listener, after_update_listener, after_delete_listener

app = FastAPI(title="Shop Management System", version="1.0.0")

# Static files & templates
app.mount("/static", StaticFiles(directory="frontend/static"), name="static")
templates = Jinja2Templates(directory="frontend/templates")

# Include API routers
app.include_router(auth.router, prefix="/api/v1")
app.include_router(employees.router, prefix="/api/v1")
app.include_router(categories.router, prefix="/api/v1")
app.include_router(products.router, prefix="/api/v1")
app.include_router(sales.router, prefix="/api/v1")
app.include_router(returns.router, prefix="/api/v1")
app.include_router(settings_router.router, prefix="/api/v1")
app.include_router(expenses.router, prefix="/api/v1")
app.include_router(salaries.router, prefix="/api/v1")
app.include_router(notifications.router, prefix="/api/v1")
app.include_router(reports.router, prefix="/api/v1")
app.include_router(udhar.router, prefix="/api/v1")
app.include_router(expired_products.router, prefix="/api/v1")
app.include_router(batches.router, prefix="/api/v1")
app.include_router(dashboard.router, prefix="/api/v1")

# Background expiry checker
async def expiry_checker():
    while True:
        from core.database import SessionLocal
        db = SessionLocal()
        try:
            from services.notification_service import NotificationService
            service = NotificationService(db)
            service.create_expiry_notifications()
        except Exception as e:
            print(f"Expiry check error: {e}")
        finally:
            db.close()
        await asyncio.sleep(3600)

def attach_audit_listeners():
    for mapper in Base.registry.mappers:
        cls = mapper.class_
        if cls.__name__ == 'AuditLog':
            continue
        event.listen(cls, 'after_insert', after_insert_listener)
        event.listen(cls, 'before_update', before_update_listener)
        event.listen(cls, 'after_update', after_update_listener)
        event.listen(cls, 'after_delete', after_delete_listener)

@app.on_event("startup")
async def startup():
    Base.metadata.create_all(bind=engine)
    attach_audit_listeners()

    from core.database import SessionLocal
    db = SessionLocal()
    try:
        if db.query(Category).count() == 0:
            default_categories = ["grocery", "bakery", "snacks", "beverages", "dairy", "frozen", "household"]
            for cat_name in default_categories:
                db.add(Category(name=cat_name, description=f"{cat_name} items"))
            db.commit()
    finally:
        db.close()
    asyncio.create_task(expiry_checker())

@app.get("/", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {
        "request": request,
        "shop_name": app_settings.SHOP_NAME
    })

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard_page(request: Request):
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "shop_name": app_settings.SHOP_NAME
    })

@app.get("/inventory", response_class=HTMLResponse)
async def inventory_page(request: Request):
    return templates.TemplateResponse("inventory.html", {
        "request": request,
        "shop_name": app_settings.SHOP_NAME
    })

@app.get("/sales", response_class=HTMLResponse)
async def sales_page(request: Request):
    return templates.TemplateResponse("sales.html", {
        "request": request,
        "shop_name": app_settings.SHOP_NAME
    })

@app.get("/employees", response_class=HTMLResponse)
async def employees_page(request: Request):
    return templates.TemplateResponse("employees.html", {
        "request": request,
        "shop_name": app_settings.SHOP_NAME
    })

@app.get("/udhar", response_class=HTMLResponse)
async def udhar_page(request: Request):
    return templates.TemplateResponse("udhar.html", {
        "request": request,
        "shop_name": app_settings.SHOP_NAME
    })

@app.get("/expenses", response_class=HTMLResponse)
async def expenses_page(request: Request):
    return templates.TemplateResponse("expenses.html", {
        "request": request,
        "shop_name": app_settings.SHOP_NAME
    })

@app.get("/salaries", response_class=HTMLResponse)
async def salaries_page(request: Request):
    return templates.TemplateResponse("salaries.html", {
        "request": request,
        "shop_name": app_settings.SHOP_NAME
    })

@app.get("/reports", response_class=HTMLResponse)
async def reports_page(request: Request):
    return templates.TemplateResponse("reports.html", {
        "request": request,
        "shop_name": app_settings.SHOP_NAME
    })

@app.get("/settings", response_class=HTMLResponse)
async def settings_page(request: Request):
    return templates.TemplateResponse("settings.html", {
        "request": request,
        "shop_name": app_settings.SHOP_NAME
    })

@app.get("/returns", response_class=HTMLResponse)
async def returns_page(request: Request):
    return templates.TemplateResponse("returns.html", {
        "request": request,
        "shop_name": app_settings.SHOP_NAME
    })

@app.get("/all-notifications", response_class=HTMLResponse)
async def all_notifications_page(request: Request):
    return templates.TemplateResponse("notifications_all.html", {
        "request": request,
        "shop_name": app_settings.SHOP_NAME
    })

@app.get("/expired-products", response_class=HTMLResponse)
async def expired_products_page(request: Request):
    return templates.TemplateResponse("expired_products_page.html", {
        "request": request,
        "shop_name": app_settings.SHOP_NAME
    })