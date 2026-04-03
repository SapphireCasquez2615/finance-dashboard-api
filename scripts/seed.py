"""
Seed script – populates the database with demo users and financial records.

Run:  python -m scripts.seed
"""

import random
from datetime import datetime, timedelta, timezone

from app.core.security import hash_password
from app.db.session import Base, SessionLocal, engine
from app.models.models import FinancialRecord, RecordTypeEnum, RoleEnum, User


CATEGORIES_INCOME = ["Salary", "Freelance", "Investments", "Dividends", "Refunds"]
CATEGORIES_EXPENSE = [
    "Rent", "Groceries", "Utilities", "Transport", "Entertainment",
    "Healthcare", "Education", "Dining Out", "Subscriptions", "Insurance",
]


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # ── Users ─────────────────────────────────────────────
        users_data = [
            ("admin", "admin@financedash.com", "Admin User", RoleEnum.ADMIN),
            ("analyst", "analyst@financedash.com", "Analyst User", RoleEnum.ANALYST),
            ("viewer", "viewer@financedash.com", "Viewer User", RoleEnum.VIEWER),
        ]
        users = []
        for username, email, full_name, role in users_data:
            existing = db.query(User).filter(User.username == username).first()
            if existing:
                users.append(existing)
                continue
            user = User(
                username=username,
                email=email,
                full_name=full_name,
                hashed_password=hash_password("Password1"),
                role=role,
            )
            db.add(user)
            db.flush()
            users.append(user)
            print(f"  Created user: {username} ({role.value}) – password: Password1")

        admin = users[0]

        # ── Financial Records (6 months of data) ──────────────
        if db.query(FinancialRecord).count() > 0:
            print("  Records already exist, skipping.")
            db.commit()
            return

        now = datetime.now(timezone.utc)
        records = []
        for month_offset in range(6):
            month_start = now.replace(day=1) - timedelta(days=30 * month_offset)

            # 2-3 income records per month
            for _ in range(random.randint(2, 3)):
                records.append(FinancialRecord(
                    amount=round(random.uniform(1000, 8000), 2),
                    type=RecordTypeEnum.INCOME,
                    category=random.choice(CATEGORIES_INCOME),
                    date=month_start + timedelta(days=random.randint(0, 27)),
                    description=f"Income entry for {month_start.strftime('%B %Y')}",
                    created_by=admin.id,
                ))

            # 5-8 expense records per month
            for _ in range(random.randint(5, 8)):
                records.append(FinancialRecord(
                    amount=round(random.uniform(50, 3000), 2),
                    type=RecordTypeEnum.EXPENSE,
                    category=random.choice(CATEGORIES_EXPENSE),
                    date=month_start + timedelta(days=random.randint(0, 27)),
                    description=f"Expense entry for {month_start.strftime('%B %Y')}",
                    created_by=admin.id,
                ))

        db.add_all(records)
        db.commit()
        print(f"  Seeded {len(records)} financial records across 6 months.")

    finally:
        db.close()


if __name__ == "__main__":
    print("Seeding database...")
    seed()
    print("Done!")
