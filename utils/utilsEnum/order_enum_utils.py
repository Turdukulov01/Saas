import enum
from sqlalchemy.dialects.postgresql import ENUM


class OrderStatusEnum(enum.Enum):
    CREATED = "created"
    PENDING = "pending"
    PAID = "paid"
    CANCELLED = "cancelled"
    FAILED = "failed"
    SHIPPED = "shipped"


order_status = ENUM(OrderStatusEnum,
                    name="order_status",
                    create_type=False
                    )
