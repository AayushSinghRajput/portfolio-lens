from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class DataIngestionLog(Base):
    __tablename__ = "data_ingestion_logs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    ticker: Mapped[str] = mapped_column(String(16), index=True, nullable=False)
    records_collected: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    status: Mapped[str] = mapped_column(String(24), nullable=False)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    collection_started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    collection_completed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
