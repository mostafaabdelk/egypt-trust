from datetime import date, time
from pydantic import BaseModel, ConfigDict

class BranchCreate(BaseModel):
    name: str
    code: str
    phone: str | None = None
    address: str | None = None
    manager_name: str | None = None
    status: str = "Active"

class UserCreate(BaseModel):
    username: str
    password: str
    full_name: str
    role: str = "Employee"
    branch_id: int | None = None
    status: str = "Active"
    can_view_lateness: bool = False

class UserUpdate(BaseModel):
    username: str
    password: str | None = None
    full_name: str
    role: str = "Employee"
    branch_id: int | None = None
    status: str = "Active"
    can_view_lateness: bool = False

class LoginRequest(BaseModel):
    username: str
    password: str

class EmployeeCreate(BaseModel):
    code: str
    name: str
    branch_id: int
    job_title: str | None = None
    status: str = "Active"
    casual_leave_quota: int = 7
    annual_leave_quota: int = 21

class AttendanceCreate(BaseModel):
    branch_id: int
    employee_name: str
    work_date: date
    check_in: time | None = None
    check_out: time | None = None
    status: str = "Present"
    attendance_penalty: float = 0
    departure_penalty: float = 0


class LeaveRequestCreate(BaseModel):
    branch_id: int
    employee_id: int | None = None
    employee_name: str
    leave_date: date
    leave_type: str = "Casual"
    status: str = "Approved"
    notes: str | None = None

class SaleCreate(BaseModel):
    branch_id: int
    employee_id: int | None = None
    sale_date: date
    operations_count: int = 1
    amount: float
    cash_amount: float = 0
    visa_amount: float = 0
    notes: str | None = None

class TokenCreate(BaseModel):
    branch_id: int
    token_date: date
    token_number: str = ""
    token_type: str = "NEW"
    employee_name: str | None = None
    status: str = "Issued"
    quantity: int = 1


class NotificationCreate(BaseModel):
    user_id: int | None = None
    title: str
    message: str
    level: str = "info"


class CompanyCreate(BaseModel):
    branch_id: int
    name: str
    code: str
    phone: str | None = None
    contact_person: str | None = None
    status: str = "Active"

class ServiceTransactionCreate(BaseModel):
    branch_id: int
    employee_id: int | None = None
    employee_name: str | None = None
    service_type: str
    service_reason: str | None = None
    service_date: date
    quantity: int = 1
    amount: float = 0
    notes: str | None = None


class ProductCreate(BaseModel):
    branch_id: int
    sku: str
    barcode: str | None = None
    name: str
    category: str = "عام"
    unit: str = "قطعة"
    price: float = 0
    cost: float = 0
    stock: float = 0
    min_stock: float = 0
    active: int = 1

class POSItemCreate(BaseModel):
    product_id: int
    quantity: float

class POSSaleCreate(BaseModel):
    branch_id: int
    cashier_user_id: int | None = None
    items: list[POSItemCreate]
    discount: float = 0
    tax: float = 0
    paid: float = 0
    payment_method: str = "Cash"


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str
