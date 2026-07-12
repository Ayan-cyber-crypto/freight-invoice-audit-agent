from fastapi import APIRouter, HTTPException

from backend.database.db import SessionLocal
from backend.database.models import AuditResult

router = APIRouter(tags=["History"])


@router.get("/history")
def get_history():

    db = SessionLocal()

    audits = db.query(AuditResult).all()

    db.close()

    if not audits:
        return {
            "message": "No audit history found."
        }

    return audits


@router.get("/history/{invoice_number}")
def get_invoice_history(invoice_number: str):

    db = SessionLocal()

    audits = (
        db.query(AuditResult)
        .filter(AuditResult.invoice_number == invoice_number)
        .all()
    )

    db.close()

    if not audits:
        raise HTTPException(
            status_code=404,
            detail="Invoice not found."
        )

    return audits