from sqlalchemy import Boolean, Column, Date, String
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Customer(Base):
    __tablename__ = "customers"
    email = Column(String)
    nic_number = Column(String)
    date_of_birth = Column(Date)
    religion = Column(String)
    health_notes = Column(String)
    marketing_emails = Column(Boolean, default=True)
