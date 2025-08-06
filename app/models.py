from sqlalchemy import (
    Column, Integer, String, DateTime, ForeignKey,
     Enum as SQLEnum, func
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.types import Numeric as Decimal

from sqlalchemy.dialects.postgresql import UUID
import enum
from datetime import datetime
from decimal import Decimal as PyDecimal
from sqladmin import Admin, ModelView

Base = declarative_base()



class BasketStatus(enum.Enum):
    OPEN = "Open"
    CLOSED = "Closed"
    CANCELLED = "Cancelled"


class OrderStatus(enum.Enum):
    OPEN = "Open"
    PAID = "Paid"
    SENT = "Sent"
    RECEIVED = "Received"
    CANCELLED = "Cancelled"
    RETURNED = "Returned"



class Basket(Base):
    __tablename__ = 'baskets'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    price = Column(Decimal(10, 2), nullable=False, default=PyDecimal('0.00'))
    status = Column(SQLEnum(BasketStatus), default=BasketStatus.OPEN, nullable=False)
    # created_at = Column(DateTime, default=func.now(), nullable=True)
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())


    user = relationship("User", back_populates="baskets")
    basket_lines = relationship("BasketLine", back_populates="basket", cascade="all, delete-orphan")
    orders = relationship("Order", back_populates="basket")

    def __str__(self):
        return f"Basket #{self.id} - {self.status.value}"


class BasketLine(Base):
    __tablename__ = 'basket_lines'

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    basket_id = Column(Integer, ForeignKey('baskets.id'), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    price = Column(Decimal(10, 2), nullable=False)
    created_at = Column(DateTime, default=func.now(), nullable=False)


    product = relationship("Product", back_populates="basket_lines")
    basket = relationship("Basket", back_populates="basket_lines")

    def __str__(self):
        return f"BasketLine #{self.id} - Qty: {self.quantity}"


class Order(Base):
    __tablename__ = 'orders'

    id = Column(Integer, primary_key=True, autoincrement=True)
    number = Column(Integer, nullable=False, unique=True)
    basket_id = Column(Integer, ForeignKey('baskets.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    address_id = Column(Integer, ForeignKey('addresses.id'), nullable=False)
    total_price = Column(Decimal(10, 2), nullable=False)
    shipping_price = Column(Decimal(10, 2), nullable=False, default=PyDecimal('0.00'))
    shipping_method = Column(String(100), nullable=True)
    status = Column(SQLEnum(OrderStatus), default=OrderStatus.OPEN, nullable=False)
    additional_info = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())


    basket = relationship("Basket", back_populates="orders")
    user = relationship("User", back_populates="orders")
    address = relationship("Address", back_populates="orders")
    order_lines = relationship("OrderLine", back_populates="order", cascade="all, delete-orphan")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.number:
            # Generate order number starting from 10000
            # In real application, you might want to use a sequence or query max + 1
            self.number = self._generate_order_number()

    def _generate_order_number(self):

        return 10000

    def __str__(self):
        return f"Order #{self.number} - {self.status.value}"


class OrderLine(Base):
    __tablename__ = 'order_lines'

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    price = Column(Decimal(10, 2), nullable=False)
    created_at = Column(DateTime, default=func.now(), nullable=False)


    product = relationship("Product", back_populates="order_lines")
    order = relationship("Order", back_populates="order_lines")

    def __str__(self):
        return f"OrderLine #{self.id} - Qty: {self.quantity}"



class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True)
    name = Column(String(255))


    baskets = relationship("Basket", back_populates="user")
    orders = relationship("Order", back_populates="user")


class Product(Base):
    __tablename__ = 'products'

    id = Column(Integer, primary_key=True)
    name = Column(String(255))
    price = Column(Decimal(10, 2))


    basket_lines = relationship("BasketLine", back_populates="product")
    order_lines = relationship("OrderLine", back_populates="product")


class Address(Base):
    __tablename__ = 'addresses'

    id = Column(Integer, primary_key=True)
    street = Column(String(255))
    city = Column(String(100))
    postal_code = Column(String(20))


    orders = relationship("Order", back_populates="address")


# SQL
class BasketAdmin(ModelView, model=Basket):
    category = "E-commerce"
    icon = "fa-solid fa-shopping-basket"
    name = "Basket"
    name_plural = "Baskets"

    column_list = ["id", "user_id", "price", "status", "created_at"]
    column_searchable_list = ["id", "user_id", "status"]
    column_sortable_list = ["id", "price", "created_at", "status"]
    column_filters = ["status", "created_at"]

    form_columns = ["user_id", "price", "status"]

    def __str__(self):
        return "Baskets Management"


class BasketLineAdmin(ModelView, model=BasketLine):
    category = "E-commerce"
    icon = "fa-solid fa-list"
    name = "Basket Line"
    name_plural = "Basket Lines"

    column_list = ["id", "basket_id", "product_id", "quantity", "price", "created_at"]
    column_searchable_list = ["id", "basket_id", "product_id"]
    column_sortable_list = ["id", "quantity", "price", "created_at"]
    column_filters = ["basket_id", "product_id", "created_at"]

    form_columns = ["basket_id", "product_id", "quantity", "price"]


class OrderAdmin(ModelView, model=Order):
    category = "Orders"
    icon = "fa-solid fa-file-invoice"
    name = "Order"
    name_plural = "Orders"

    column_list = [
        "id", "number", "user_id", "total_price",
        "shipping_price", "status", "created_at"
    ]
    column_searchable_list = ["number", "user_id", "status", "shipping_method"]
    column_sortable_list = [
        "id", "number", "total_price", "shipping_price",
        "created_at", "status"
    ]
    column_filters = ["status", "created_at", "shipping_method"]

    form_columns = [
        "basket_id", "user_id", "address_id", "total_price",
        "shipping_price", "shipping_method", "status", "additional_info"
    ]

    column_formatters = {
        "total_price": lambda m, a: f"${m.total_price:.2f}",
        "shipping_price": lambda m, a: f"${m.shipping_price:.2f}",
    }


class OrderLineAdmin(ModelView, model=OrderLine):
    category = "Orders"
    icon = "fa-solid fa-clipboard-list"
    name = "Order Line"
    name_plural = "Order Lines"

    column_list = ["id", "order_id", "product_id", "quantity", "price", "created_at"]
    column_searchable_list = ["id", "order_id", "product_id"]
    column_sortable_list = ["id", "quantity", "price", "created_at"]
    column_filters = ["order_id", "product_id", "created_at"]

    form_columns = ["order_id", "product_id", "quantity", "price"]

    column_formatters = {
        "price": lambda m, a: f"${m.price:.2f}",
    }


class UserAdmin(ModelView, model=User):
    category = "Users"
    icon = "fa-solid fa-users"
    name = "User"
    name_plural = "Users"

    column_list = ["id", "email", "name"]
    column_searchable_list = ["email", "name"]
    column_sortable_list = ["id", "email", "name"]




class ProductAdmin(ModelView, model=Product):
    category = "Catalog"
    icon = "fa-solid fa-box"
    name = "Product"
    name_plural = "Products"

    column_list = ["id", "name", "price"]
    column_searchable_list = ["name"]
    column_sortable_list = ["id", "name", "price"]

    column_formatters = {
        "price": lambda m, a: f"${m.price:.2f}",
    }



class AddressAdmin(ModelView, model=Address):
    category = "Users"
    icon = "fa-solid fa-map-marker-alt"
    name = "Address"
    name_plural = "Addresses"

    column_list = ["id", "street", "city", "postal_code"]
    column_searchable_list = ["street", 'city', "postal_code"]
    column_sortable_list = ["id", "city", "postal_code"]






def create_tables(engine):

    Base.metadata.create_all(bind=engine)



if __name__ == "__main__":
    from sqlalchemy import create_engine
