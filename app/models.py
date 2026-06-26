"""
SQLAlchemy ORM models for the Address Book application.

Defines the database schema for the Address table, including
all required fields, coordinates, and automatic timestamps.
"""

from datetime import datetime, timezone

from sqlalchemy import Float, Integer, String, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Address(Base):
    """
    ORM model representing an address in the address book.

    Attributes:
        id: Unique identifier (auto-incremented primary key).
        street: Street address line (e.g., "123 Main St").
        city: City name.
        state: State or province name.
        zip_code: Postal / ZIP code.
        country: Country name.
        latitude: Geographic latitude coordinate (-90 to 90).
        longitude: Geographic longitude coordinate (-180 to 180).
        created_at: Timestamp when the record was created (UTC).
        updated_at: Timestamp when the record was last modified (UTC).
    """

    __tablename__ = "addresses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    street: Mapped[str] = mapped_column(String(255), nullable=False)
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    state: Mapped[str] = mapped_column(String(100), nullable=False)
    zip_code: Mapped[str] = mapped_column(String(20), nullable=False)
    country: Mapped[str] = mapped_column(String(100), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    def __repr__(self) -> str:
        return (
            f"<Address(id={self.id}, street='{self.street}', "
            f"city='{self.city}', state='{self.state}', "
            f"country='{self.country}', "
            f"lat={self.latitude}, lon={self.longitude})>"
        )
