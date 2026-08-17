# 🏪 Zenvora Store – Shop Management System

**Zenvora Store** chhoti aur medium-sized dukanon (grocery, bakery, general store, mini-mart) ke liye ek complete **Shop Management System** hai.  

Isme aap apni inventory, sales, udhar (credit), expenses, salaries, reports aur settings ko ek hi jagah se control kar sakte hain.  

System **FIFO inventory**, **expiry alerts**, **partial udhar payments**, **PDF/Excel reports**, aur **FBR-ready mode** ke saath aata hai.

---

## ⭐ Key Features

- 🔐 **Owner / Employee login** with JWT authentication + rate limiting
- 👥 **Employee Management** – add, suspend, mark left
- 📦 **Inventory** – FIFO batches, expiry tracking, restock, expired removal
- 🧾 **Sales** – FIFO sale, invoice generation, invoice PDF, sale cancel with stock reversal
- 💰 **Udhar (Credit)** – partial payments, remaining amount auto-update
- 🔄 **Returns / Exchange / Correction** – full return processing
- 💸 **Expenses** – rent, salary, utility, home, other categories (auto date)
- 💵 **Salaries** – employee salary payments with notes
- 🔔 **Notifications** – expiry alerts, bell icon with dropdown, dedicated page
- 📊 **Reports** – PDF/Excel for sales, inventory, expenses, employees, expiry, udhar
- ⚙️ **Settings** – Simple/FBR mode toggle, expiry alert days, contact numbers
- 🗄️ **Expired Products Archive** – history of removed batches
- 🔍 **Powerful Search & Filters** on all list pages
- 📱 **Responsive Premium UI** – dark gold theme, glassmorphism

---

## 🛠️ Technology Stack

| Layer | Technology |
|-------|------------|
| Frontend | HTML, CSS, Vanilla JavaScript, FontAwesome |
| Backend | Python, FastAPI, Uvicorn |
| Database | SQLite (current), PostgreSQL/Supabase ready |
| ORM | SQLAlchemy 2.0 |
| Auth | JWT (python-jose) + bcrypt |
| Validation | Pydantic, Pydantic-settings |
| PDF/Excel | ReportLab, openpyxl |
| Hosting | Any Python VPS, or separate frontend + Supabase backend |

---

## 🚀 Setup Instructions (First Time)

### 1. Prerequisites

- Python 3.11 or newer
- pip (Python package manager)

### 2. Clone / Download Project

```bash
git clone <your-repo-url>
cd shop-management
```

Ya manually folder ko copy kar lo.

### 3. Create Virtual Environment (Recommended)

```bash
python -m venv venv

venv\Scripts\activate     # Windows

# source venv/bin/activate   # Mac/Linux
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Project ke root mein `.env` file banao aur ye values set karo:

```env
SHOP_NAME=Zenvora Store
SHOP_ADDRESS=123 Main Street, City
MASTER_KEY=ZENVORA AI
SECRET_KEY=a3f8b2c1d4e5f6a7b8c9d0e1f2a3b4c5
DATABASE_URL=sqlite:///./shop.db
ACCESS_TOKEN_EXPIRE_MINUTES=30
EXPIRY_ALERT_DAYS=3

FBR_API_URL=
FBR_API_KEY=
FBR_SECRET_KEY=
```

⚠️ Production mein strong `SECRET_KEY` zaroor use karo aur `MASTER_KEY` change kar do.

### 6. Run Application

```bash
uvicorn main:app --reload
```

Ab browser mein `http://127.0.0.1:8000` kholo.

Login page open hoga.

### 7. Create Owner Account

Swagger (`/docs`) ya direct UI se Owner Registration karo.

Sabse pehle owner account banana hoga – baad mein employees add kar sakte ho.

---

## 📂 Project Structure (Highlights)

```text
shop-management/

├── core/                # Config, database, security, dependencies, audit
├── models/              # SQLAlchemy models (all tables)
├── repositories/        # Data access layer (CRUD with soft-delete)
├── services/            # Business logic (sales FIFO, udhar, reports, etc.)
├── api/api_v1/          # FastAPI routers (endpoints)
├── schemas/             # Pydantic request/response models
├── utils/               # Invoice number generator, PDF/Excel utilities
├── frontend/
│   ├── templates/       # HTML pages (Jinja2)
│   └── static/
│       ├── css/         # Stylesheets
│       └── js/          # JavaScript (notifications.js etc.)
├── main.py              # FastAPI app entry point
├── requirements.txt     # Python dependencies
└── .env                 # Environment configuration
```

---

## 🔑 Default Login (After Owner Registration)

Username: awais (jo aapne register kiya)

Password: 1234567890 (jo aapne set kiya)

---

## 📜 How to Use (Quick Start)

Dashboard – stats, recent sales, quick actions.

Inventory – products add karo, restock karo, expiry dekhne ke liye Expiry Overview button use karo.

Sales – sale create karo (FIFO automatically stock deduct karega), invoice PDF download karo.

Udhar – customer ka udhar add karo, partial payments lo.

Expenses / Salaries – rozana ka kharcha aur employee salary record karo.

Reports – kisi bhi module ki PDF ya Excel report banao.

Settings – Simple/FBR mode toggle karo, contact numbers update karo.

Notifications – bell icon par click karke alerts dekho, All Notifications page par history check karo.

---

## ⚙️ Future-Ready

Database: `.env` mein `DATABASE_URL` change karke PostgreSQL ya Supabase par switch karo – code change nahi karna padega.

FBR Mode: Settings se toggle karo. Future mein FBR integration ke liye architecture tayyar hai.

Audit Trail: Har INSERT/UPDATE/DELETE automatically `audit_logs` table mein record hota hai.

---

## 🤝 Contributing

Agar aap is project ko improve karna chahte hain, to pull request bhejein.

Kisi bhi new feature ke liye pehle discussion zaroor karein.

---

## 📧 Contact

Designed & Maintained by Awais Ismail

---

## 📄 License

Yeh project internal use ke liye hai. Distribution ya commercial use ke liye author se permission lein.

---

Enjoy managing your shop digitally! 🚀