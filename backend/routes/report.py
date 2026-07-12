from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
import os

router = APIRouter()


@router.get("/download-report/{invoice_number}")
def download_report(invoice_number: str):

    report_path = f"reports/{invoice_number}_audit_report.pdf"

    if not os.path.exists(report_path):
        raise HTTPException(
            status_code=404,
            detail="Report not found."
        )

    return FileResponse(
        path=report_path,
        filename=f"{invoice_number}_audit_report.pdf",
        media_type="application/pdf"
    )