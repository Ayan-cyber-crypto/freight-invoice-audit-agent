from fastapi import APIRouter

from backend.database.db import SessionLocal
from backend.database.models import (
    Contract,
    Invoice,
    Shipment,
    AuditResult
)

router = APIRouter()


@router.get("/dashboard")
def dashboard():

    db = SessionLocal()

    total_contracts = db.query(Contract).count()
    total_invoices = db.query(Invoice).count()
    total_shipments = db.query(Shipment).count()
    total_audits = db.query(AuditResult).count()

    passed = db.query(AuditResult).filter(
        AuditResult.status == "PASSED"
    ).count()

    failed = db.query(AuditResult).filter(
        AuditResult.status == "FAILED"
    ).count()

    skipped = db.query(AuditResult).filter(
        AuditResult.status == "SKIPPED"
    ).count()

    pass_percentage = (
        round((passed / total_audits) * 100, 2)
        if total_audits else 0
    )

    fail_percentage = (
        round((failed / total_audits) * 100, 2)
        if total_audits else 0
    )

    db.close()

    return {
        "total_contracts": total_contracts,
        "total_invoices": total_invoices,
        "total_shipments": total_shipments,
        "total_audits": total_audits,
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "pass_percentage": pass_percentage,
        "fail_percentage": fail_percentage
    }