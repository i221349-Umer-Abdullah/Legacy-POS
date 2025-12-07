"""
Utility to migrate legacy text databases into the new Flask/SQL database.

Usage:
    python legacy_import.py --db sqlite:///pos.db
"""

import argparse
import os

from flask_app import create_app
from flask_app.extensions import db
from flask_app.models import Coupon, Customer, Employee, Item, Role


def import_employees(base_path: str):
    path = os.path.join(base_path, "Database", "employeeDatabase.txt")
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) < 5:
                continue
            username, role_raw, first, last, password = parts[0], parts[1], parts[2], parts[3], parts[4]
            role = Role.admin if role_raw.lower().startswith("admin") else Role.cashier
            full_name = f"{first} {last}"
            if Employee.query.filter_by(username=username).first():
                continue
            emp = Employee(username=username, name=full_name, role=role)
            emp.set_password(password)
            db.session.add(emp)


def import_items(base_path: str):
    path_sale = os.path.join(base_path, "Database", "itemDatabase.txt")
    path_rental = os.path.join(base_path, "Database", "rentalDatabase.txt")

    def load(path, is_rentable: bool, is_for_sale: bool):
        if not os.path.exists(path):
            return
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) < 4:
                    continue
                item_id, name, price, stock = parts[0], parts[1], parts[2], parts[3]
                if Item.query.filter_by(name=name).first():
                    continue
                item = Item(name=name, price=float(price), stock=int(stock), is_rentable=is_rentable, is_for_sale=is_for_sale)
                db.session.add(item)

    load(path_sale, is_rentable=False, is_for_sale=True)
    load(path_rental, is_rentable=True, is_for_sale=True)


def import_coupons(base_path: str):
    path = os.path.join(base_path, "Database", "couponNumber.txt")
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            code = line.strip()
            if not code:
                continue
            if Coupon.query.filter_by(code=code).first():
                continue
            db.session.add(Coupon(code=code, discount_rate=0.10, active=True))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="sqlite:///pos.db")
    parser.add_argument("--base-path", default=".")
    args = parser.parse_args()

    app = create_app()
    app.config["SQLALCHEMY_DATABASE_URI"] = args.db
    with app.app_context():
        db.create_all()
        import_employees(args.base_path)
        import_items(args.base_path)
        import_coupons(args.base_path)
        db.session.commit()
    print("Legacy import complete")


if __name__ == "__main__":
    main()
