from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import BigInteger, Date, DateTime, ForeignKey, Index, Numeric, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class HistoricalPrice(Base):
    __tablename__ = "historical_prices"
    __table_args__ = (
        UniqueConstraint("stock_id", "price_date", name="uq_historical_prices_stock_date"),
        Index("ix_historical_prices_stock_date", "stock_id", "price_date"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    stock_id: Mapped[int] = mapped_column(
        ForeignKey("stocks.id", ondelete="CASCADE"), nullable=False
    )
    price_date: Mapped[date] = mapped_column(Date, nullable=False)
    open_price: Mapped[Decimal | None] = mapped_column(Numeric(14, 4), nullable=True)
    high_price: Mapped[Decimal | None] = mapped_column(Numeric(14, 4), nullable=True)
    low_price: Mapped[Decimal | None] = mapped_column(Numeric(14, 4), nullable=True)
    close_price: Mapped[Decimal] = mapped_column(Numeric(14, 4), nullable=False)
    adjusted_close: Mapped[Decimal] = mapped_column(Numeric(14, 4), nullable=False)
    volume: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    stock: Mapped["Stock"] = relationship(back_populates="historical_prices")
