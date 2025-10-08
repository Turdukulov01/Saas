import enum
from sqlalchemy import Enum

class PaymentStatusEnum(str, enum.Enum):
    INITIATED = "initiated"
    PENDING   = "pending"
    SUCCESS   = "success"
    FAILED    = "failed"
    REFUNDED  = "refunded"

payment_status = Enum(PaymentStatusEnum, name="payment_status")
