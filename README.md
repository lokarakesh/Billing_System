# Billing System

A production-ready billing web application built with FastAPI, SQLAlchemy, Jinja2, and SQLite.

## Tech Stack

| Layer         | Technology                        |
|---------------|-----------------------------------|
| Backend       | Python 3.11+, FastAPI             |
| ORM           | SQLAlchemy 2.x (sync)             |
| Database      | SQLite (dev)
| Templates     | Jinja2                            |
| Background    | FastAPI BackgroundTasks            |
| Email         | Mock (logs to file + console)     |
| Testing       | pytest + httpx TestClient         |

---

## Design Principles Applied

- SOLID — each service class has a single responsibility; dependencies injected via FastAPI `Depends()`
- DRY — shared logic in services; base template for all HTML pages
- PEP 8 — enforced throughout; type hints on all function signatures
- Modular — `api/`, `services/`, `models/`, `schemas/`, `templates/` are fully decoupled layers

---

## Assumptions Made

1. **Currency** — generic (works with any currency using whole-number denominations).
2. **Denominations** — fixed set: `[500, 100, 50, 20, 10, 5, 2, 1]`. Configurable via `Settings.denominations` in `.env`.
3. **Balance denominations** — greedy algorithm (largest-first). The shop is assumed to always have enough of the listed denominations to make change; available counts entered on the billing form are used to constrain the breakdown.
4. **Rounding** — net price is floored (rounded down) to the nearest whole number before calculating balance.
5. **Email** — mocked: invoices are written to `invoice_emails.log` and logged to stdout. Replace `EmailService._send()` with real SMTP/SendGrid logic.
6. **Auth** — no authentication (as specified). Add FastAPI middleware or OAuth2 if needed.
7. **Stock deduction** — happens immediately on bill generation within the same transaction.
8. **SQLite** — the default `DATABASE_URL` in `.env.example` uses SQLite.

---

## Project Structure

```
billing_system/
├── app/
│   ├── api/v1/
│   │   ├── endpoints/
│   │   │   ├── billing.py      # REST: generate bill, purchase history
│   │   │   ├── products.py     # REST: product CRUD
│   │   │   └── views.py        # HTML pages (Jinja2)
│   │   └── router.py
│   ├── core/
│   │   └── config.py           # pydantic-settings (.env)
│   ├── db/
│   │   ├── session.py          # engine, SessionLocal, get_db
│   │   └── init_db.py          # table creation + seed
│   ├── models/
│   │   ├── product.py
│   │   └── purchase.py
│   ├── schemas/
│   │   ├── product.py
│   │   └── billing.py
│   ├── services/
│   │   ├── billing_service.py         # core billing logic
│   │   ├── product_service.py         # product CRUD logic
│   │   ├── denomination_calculator.py # greedy change algorithm
│   │   └── email_service.py           # mock invoice dispatch
│   ├── templates/              # Jinja2 HTML
│   │   ├── base.html
│   │   ├── billing.html        # Page 1 — billing form
│   │   ├── bill_result.html    # Page 2 — bill output
│   │   ├── history.html        # purchase history
│   │   └── products.html       # product management
│   └── main.py                 # FastAPI app factory
├── tests/
│   ├── conftest.py
│   ├── test_products.py
│   ├── test_billing.py
│   ├── test_denomination_calculator.py
│   └── test_views.py
├── .env.example
├── pytest.ini
├── requirements.txt
├── run.py
└── README.md
```

---

## Quick Start

### 1. Clone & install

```bash
cd billing_system
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env if needed — defaults use SQLite for zero-config setup
```

### 3. Run (SQLite — zero config)

```bash
python run.py
# OR
uvicorn app.main:app --reload
```

Open **http://localhost:8000** in your browser.


```

Tables are created automatically on startup. Demo products are seeded if the `products` table is empty.

---

## Pages

| URL                  | Description                        |
|----------------------|------------------------------------|
| `/`                  | Billing form (Page 1)              |
| `/bill/{id}`         | Bill result / invoice (Page 2)     |
| `/history`           | Customer purchase history          |
| `/products-page`     | Product management (CRUD)          |
| `/api/docs`          | Interactive Swagger UI             |
| `/api/redoc`         | ReDoc API documentation            |

---

## Running Tests

```bash
pytest
# With coverage (install pytest-cov first):
pip install pytest-cov
pytest --cov=app --cov-report=term-missing
```

Tests use an isolated SQLite file (`test_billing.db`). Each test rolls back its transaction for isolation.

---

## Invoice Email

Invoices are **not sent via real email**. Instead, they are:
- Logged to **stdout** (visible in terminal)
- Appended to **`invoice_emails.log`** (created in the working directory)

To enable real email, replace the `EmailService._send()` method body in `app/services/email_service.py`.

---

## API Endpoints (summary)

### Products
| Method | Path                      | Description          |
|--------|---------------------------|----------------------|
| GET    | `/api/v1/products/`       | List all products    |
| POST   | `/api/v1/products/`       | Create product       |
| GET    | `/api/v1/products/{id}`   | Get product by ID    |
| PATCH  | `/api/v1/products/{id}`   | Update product       |
| DELETE | `/api/v1/products/{id}`   | Delete product       |

### Billing
| Method | Path                              | Description               |
|--------|-----------------------------------|---------------------------|
| POST   | `/api/v1/billing/generate`        | Generate bill             |
| GET    | `/api/v1/billing/purchases`       | History by email (`?email=`) |
| GET    | `/api/v1/billing/purchases/{id}`  | Purchase detail           |