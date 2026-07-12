from sqlalchemy import Column, Integer, String, Float, Text, ForeignKey
from sqlalchemy.orm import relationship

from backend.database.db import Base


class Contract(Base):
    __tablename__ = "contracts"

    id = Column(Integer, primary_key=True, index=True)

    contract_id = Column(String, unique=True, index=True)
    carrier_name = Column(String)
    origin = Column(String)
    destination = Column(String)
    rate_per_kg = Column(Float)
    fuel_surcharge = Column(Float)
    gst = Column(Float)
    payment_terms = Column(String)

    pdf_path = Column(String)


class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)

    invoice_number = Column(String, unique=True, index=True)
    carrier_name = Column(String)
    shipment_id = Column(String)
    total_amount = Column(Float)

    pdf_path = Column(String)


class Shipment(Base):
    __tablename__ = "shipments"

    id = Column(Integer, primary_key=True, index=True)

    shipment_id = Column(String, unique=True, index=True)
    carrier_name = Column(String)
    origin = Column(String)
    destination = Column(String)
    actual_weight = Column(Float)

    pdf_path = Column(String)


class AuditResult(Base):
    __tablename__ = "audit_results"

    id = Column(Integer, primary_key=True, index=True)

    invoice_number = Column(String)

    rule = Column(String)
    status = Column(String)

    expected = Column(Text)
    actual = Column(Text)
    difference = Column(Text)

    message = Column(Text)
    ai_explanation = Column(Text)


# Why are we storing pdf_path?

# Instead of saving the PDF inside the database, we save its location, for example:

# uploads/contracts/contract1.pdf

# This is the standard approach because PDFs can be large.