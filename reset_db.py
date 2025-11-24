from app.database import Base, engine, SessionLocal
from app import models
from app.core.security import hash_password
from datetime import datetime


def reset_database():
    print("⚙️ Dropping and recreating all tables...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("✅ Schema reset complete.")

    db = SessionLocal()

    try:
        default_groups = ["Admin", "Company", "Staff"]
        for name in default_groups:
            existing = db.query(models.UserGroup).filter(models.UserGroup.name == name).first()
            if not existing:
                db_group = models.UserGroup(name=name, is_active=True, created_at=datetime.utcnow())
                db.add(db_group)
                print(f"✅ User group created → {name}")
            else:
                print(f"ℹ️ User group '{name}' already exists")

        db.commit()

        admin_exists = db.query(models.User).filter(models.User.username == "admin").first()
        if not admin_exists:
            admin_group = db.query(models.UserGroup).filter(models.UserGroup.name == "Admin").first()

            admin_user = models.User(
                username="admin",
                first_name="System",
                last_name="Admin",
                email="admin@example.com",
                hashed_password=hash_password("admin123"),
                is_active=True,
                user_group_id=admin_group.id if admin_group else None,
                date_joined=datetime.utcnow(),
            )

            db.add(admin_user)
            db.commit()
            print("✅ Default admin created → username: admin | password: admin123")
        else:
            print("ℹ️ Admin user already exists, skipping creation.")

    except Exception as e:
        db.rollback()
        print(f"❌ Error during reset:\n{e}")

    finally:
        db.close()
        print("🔒 Database connection closed.")


if __name__ == "__main__":
    reset_database()
