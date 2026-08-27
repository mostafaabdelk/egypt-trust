from sqlalchemy import Column, Integer, String, Float, Date, Time, ForeignKey, DateTime
from datetime import time
from sqlalchemy.sql import func
from .database import Base

class Branch(Base):
    __tablename__ = "branches"
    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False, unique=True)
    code = Column(String(30), nullable=False, unique=True)
    phone = Column(String(50), nullable=True)
    address = Column(String(250), nullable=True)
    manager_name = Column(String(150), nullable=True)
    status = Column(String(30), default="Active")


class BranchPermission(Base):
    __tablename__ = "branch_permissions"
    id = Column(Integer, primary_key=True)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False, unique=True)
    permissions = Column(String(2000), nullable=False, default="{}")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(80), nullable=False, unique=True)
    password = Column(String(200), nullable=False)
    full_name = Column(String(150), nullable=False)
    role = Column(String(40), default="Employee")
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=True)
    status = Column(String(30), default="Active")
    can_view_lateness = Column(Integer, default=0)
    must_change_password = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())

class AuthSession(Base):
    __tablename__ = "auth_sessions"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    token_hash = Column(String(128), nullable=False, unique=True)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    revoked_at = Column(DateTime, nullable=True)

class Employee(Base):
    __tablename__ = "employees"
    id = Column(Integer, primary_key=True)
    code = Column(String(50), nullable=False, unique=True)
    name = Column(String(150), nullable=False)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)
    job_title = Column(String(100))
    status = Column(String(30), default="Active")
    casual_leave_quota = Column(Integer, default=7)
    annual_leave_quota = Column(Integer, default=21)
    created_at = Column(DateTime, server_default=func.now())

class BranchWorkSchedule(Base):
    __tablename__ = "branch_work_schedules"
    id = Column(Integer, primary_key=True)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False, unique=True)
    start_time = Column(Time, nullable=False, default=time(9, 0))
    end_time = Column(Time, nullable=False, default=time(17, 0))
    grace_minutes = Column(Integer, default=0)
    status = Column(String(30), default="Active")
    created_at = Column(DateTime, server_default=func.now())

class WorkSchedule(Base):
    __tablename__ = "work_schedules"
    id = Column(Integer, primary_key=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False, unique=True)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)
    start_time = Column(Time, nullable=False, default=time(9, 0))
    end_time = Column(Time, nullable=False, default=time(17, 0))
    grace_minutes = Column(Integer, default=0)
    status = Column(String(30), default="Active")
    created_at = Column(DateTime, server_default=func.now())

class Attendance(Base):
    __tablename__ = "attendance"
    id = Column(Integer, primary_key=True)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=True)
    employee_name = Column(String(150), nullable=False)
    work_date = Column(Date, nullable=False)
    check_in = Column(Time)
    check_out = Column(Time)
    status = Column(String(30), default="Present")
    attendance_penalty = Column(Float, default=0)
    departure_penalty = Column(Float, default=0)
    late_minutes = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())


class LeaveRequest(Base):
    __tablename__ = "leave_requests"
    id = Column(Integer, primary_key=True)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=True)
    employee_name = Column(String(150), nullable=False)
    leave_date = Column(Date, nullable=False)
    leave_type = Column(String(40), default="Casual")
    status = Column(String(30), default="Approved")
    notes = Column(String(300))
    shift_closed = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())

class DailySale(Base):
    __tablename__ = "daily_sales"
    id = Column(Integer, primary_key=True)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=True)
    sale_date = Column(Date, nullable=False)
    operations_count = Column(Integer, default=1, nullable=False)
    amount = Column(Float, default=0)
    cash_amount = Column(Float, default=0)
    visa_amount = Column(Float, default=0)
    notes = Column(String(300))
    created_at = Column(DateTime, server_default=func.now())

class Token(Base):
    __tablename__ = "tokens"
    id = Column(Integer, primary_key=True)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)
    token_date = Column(Date, nullable=False)
    token_number = Column(String(50), nullable=False)
    token_type = Column(String(30), default="NEW")
    employee_name = Column(String(150))
    status = Column(String(30), default="Issued")
    quantity = Column(Integer, default=1)
    created_at = Column(DateTime, server_default=func.now())


class TokenMovement(Base):
    __tablename__ = "token_movements"
    id = Column(Integer, primary_key=True)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    movement_date = Column(Date, nullable=False)
    movement_type = Column(String(40), nullable=False)
    token_type = Column(String(30), nullable=False, default="WORKING")
    quantity = Column(Integer, nullable=False, default=0)
    balance_before = Column(Integer, nullable=False, default=0)
    balance_after = Column(Integer, nullable=False, default=0)
    reference_id = Column(Integer, nullable=True)
    notes = Column(String(300))
    created_at = Column(DateTime, server_default=func.now())


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    username = Column(String(80))
    action = Column(String(80), nullable=False)
    entity = Column(String(80))
    details = Column(String(500))
    created_at = Column(DateTime, server_default=func.now())

class Notification(Base):
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    title = Column(String(150), nullable=False)
    message = Column(String(500), nullable=False)
    level = Column(String(30), default="info")
    is_read = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())


class AppSetting(Base):
    __tablename__ = "app_settings"
    id = Column(Integer, primary_key=True)
    key = Column(String(100), nullable=False, unique=True)
    value = Column(String(500), nullable=False, default="")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class ShiftClosure(Base):
    __tablename__ = "shift_closures"
    id = Column(Integer, primary_key=True)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)
    close_date = Column(Date, nullable=False)
    closed_at = Column(DateTime, server_default=func.now())
    sales_total = Column(Float, default=0)
    sales_count = Column(Integer, default=0)
    cash_total = Column(Float, default=0)
    visa_total = Column(Float, default=0)
    attendance_total = Column(Integer, default=0)
    present_total = Column(Integer, default=0)
    absent_total = Column(Integer, default=0)
    mission_total = Column(Integer, default=0)
    late_total = Column(Integer, default=0)
    late_minutes_total = Column(Integer, default=0)
    services_total = Column(Integer, default=0)
    tokens_used = Column(Integer, default=0)
    tokens_opening = Column(Integer, default=0)
    tokens_closing = Column(Integer, default=0)
    anshlaiz_opening = Column(Integer, default=0)
    anshlaiz_closing = Column(Integer, default=0)
    pos_closing = Column(Integer, default=0)


class Company(Base):
    __tablename__ = "companies"
    id = Column(Integer, primary_key=True)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)
    name = Column(String(200), nullable=False)
    code = Column(String(50), nullable=False)
    phone = Column(String(50))
    contact_person = Column(String(150))
    status = Column(String(30), default="Active")
    created_at = Column(DateTime, server_default=func.now())

class ServiceTransaction(Base):
    __tablename__ = "service_transactions"
    id = Column(Integer, primary_key=True)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=True)
    employee_name = Column(String(150))
    service_type = Column(String(50), nullable=False)
    service_reason = Column(String(30), nullable=True)
    service_date = Column(Date, nullable=False)
    quantity = Column(Integer, default=1)
    amount = Column(Float, default=0)
    notes = Column(String(300))
    created_at = Column(DateTime, server_default=func.now())


class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)
    sku = Column(String(60), nullable=False)
    barcode = Column(String(80), nullable=True)
    name = Column(String(200), nullable=False)
    category = Column(String(100), default="عام")
    unit = Column(String(30), default="قطعة")
    price = Column(Float, default=0)
    cost = Column(Float, default=0)
    stock = Column(Float, default=0)
    min_stock = Column(Float, default=0)
    active = Column(Integer, default=1)
    created_at = Column(DateTime, server_default=func.now())

class POSSale(Base):
    __tablename__ = "pos_sales"
    id = Column(Integer, primary_key=True)
    invoice_no = Column(String(50), nullable=False, unique=True)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)
    cashier_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    sale_date = Column(DateTime, server_default=func.now())
    subtotal = Column(Float, default=0)
    discount = Column(Float, default=0)
    tax = Column(Float, default=0)
    total = Column(Float, default=0)
    paid = Column(Float, default=0)
    change = Column(Float, default=0)
    payment_method = Column(String(30), default="Cash")

class POSSaleItem(Base):
    __tablename__ = "pos_sale_items"
    id = Column(Integer, primary_key=True)
    sale_id = Column(Integer, ForeignKey("pos_sales.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    product_name = Column(String(200), nullable=False)
    quantity = Column(Float, default=1)
    unit_price = Column(Float, default=0)
    total = Column(Float, default=0)
