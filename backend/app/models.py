from sqlalchemy import BigInteger, CheckConstraint, Date, ForeignKey, Integer, Numeric, Text, TIMESTAMP
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class Product(Base):
    __tablename__ = "dim_product"
    product_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    product_name: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(Text, nullable=False)
    brand: Mapped[str] = mapped_column(Text, nullable=False)

class Store(Base):
    __tablename__ = "dim_store"
    store_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    store_name: Mapped[str] = mapped_column(Text, nullable=False)
    region: Mapped[str] = mapped_column(Text, nullable=False)
    city: Mapped[str] = mapped_column(Text, nullable=False)

class Sale(Base):
    __tablename__ = "fact_sales"
    __table_args__ = (CheckConstraint("quantity > 0", name="ck_fact_sales_quantity"),)
    sale_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    sale_date: Mapped[object] = mapped_column(Date, nullable=False)
    product_id: Mapped[int] = mapped_column(ForeignKey("dim_product.product_id"), nullable=False)
    store_id: Mapped[int] = mapped_column(ForeignKey("dim_store.store_id"), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    net_amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
