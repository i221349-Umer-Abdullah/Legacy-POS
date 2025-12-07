# Modernized POS (Flask)

This folder contains a lightweight web-based replacement for the legacy Swing POS. It uses Flask + SQLAlchemy + Bcrypt and a relational database (SQLite by default).

## Quick start
1) Install deps (ideally in a venv): `pip install -r requirements.txt`
2) Run the API: `python -m flask_app.run` (listens on http://127.0.0.1:5000)
3) Create the first admin: `curl -X POST http://127.0.0.1:5000/api/auth/bootstrap-admin -H "Content-Type: application/json" -d '{"username":"admin","password":"change-me","name":"Admin User"}'`
4) Use the returned bearer token for subsequent requests: `Authorization: Bearer <token>`

## Legacy data migration
You can import the legacy `.txt` data into the new database:
```
python legacy_import.py --db sqlite:///pos.db --base-path .
```
This pulls employees, items, and coupons from `Database/` and writes them into the SQL database.

## Key endpoints (JSON)
- Health: `GET /health`
- Auth: `POST /api/auth/login` → bearer token
- Admin (admin role required):
  - `POST /api/admin/employees` (username, password, name, role)
  - `GET /api/admin/employees`
  - `PATCH /api/admin/employees/<id>`
  - `POST /api/admin/items`, `PATCH /api/admin/items/<id>`
  - `POST /api/admin/coupons`, `GET /api/admin/coupons`
- POS (cashier role required):
  - `GET /api/pos/items`
  - `POST /api/pos/sales` with `items:[{item_id,quantity}]`, optional `coupon`, `customer_phone`
  - `POST /api/pos/rentals` with `customer_phone`, optional `customer_name`, `items`
  - `POST /api/pos/returns` with `reason:"rental"|"unsatisfactory"`, `customer_phone` (for rental), `items`

## Configuration
Environment variables (see `flask_app/config.py`):
- `DATABASE_URL` (default `sqlite:///pos.db`)
- `SECRET_KEY`
- `DEFAULT_TAX_RATE` (e.g., `0.06`)
- `LATE_FEE_RATE` (e.g., `0.10`)
- `RENTAL_DAYS` (e.g., `14`)

## Notes / next steps
- Add proper authentication/authorization middleware for production (JWT refresh, password policies, rate limiting).
- Replace float with decimal for currency accuracy.
- Build a frontend (SPA or server-rendered) that consumes these APIs.
- Expand tests (unit + integration) around sales, rentals, returns, coupons, and permissions.
