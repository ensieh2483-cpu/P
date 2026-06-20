from app import db, create_app
from app.models import Admin, User, ReferralCode
from datetime import datetime

def setup_database():
    app = create_app()
    with app.app_context():
        # ایجاد ادمین فقط در صورتی که وجود نداشته باشد
        admin = Admin.query.filter_by(username='admin').first()
        if not admin:
            admin = Admin(username='admin')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("✅ Admin created: admin / admin123")
        else:
            print("ℹ️ Admin already exists, skipping creation.")

        # ایجاد کاربر تست (اختیاری)
        user = User.query.filter_by(username='testuser').first()
        if not user:
            user = User(username='testuser', account_type='noob', is_active=True, allowed_entries=5)
            user.set_password('test123')
            db.session.add(user)
            db.session.commit()
            print("✅ Test user created: testuser / test123")
        else:
            print("ℹ️ Test user already exists, skipping creation.")

        # ایجاد کدهای معرف (اختیاری)
        if not ReferralCode.query.filter_by(code='VIP2024').first():
            ref = ReferralCode(code='VIP2024', is_golden=False, created_by_admin_id=admin.id)
            db.session.add(ref)
            db.session.commit()
            print("✅ VIP2024 created")
        else:
            print("ℹ️ VIP2024 already exists")

        if not ReferralCode.query.filter_by(code='GOLDEN2024').first():
            golden = ReferralCode(code='GOLDEN2024', is_golden=True, created_by_admin_id=admin.id)
            db.session.add(golden)
            db.session.commit()
            print("✅ GOLDEN2024 created")
        else:
            print("ℹ️ GOLDEN2024 already exists")

        print("\n" + "="*50)
        print("✅ Setup completed!")
        print("\n👑 Admin: admin / admin123 (ورود از /admin/login)")
        print("👤 Test: testuser / test123 (ورود از /login)")
        print("🔑 VIP2024 (Normal) | GOLDEN2024 (Golden)")
        print("="*50)

if __name__ == '__main__':
    setup_database()