from fastapi import APIRouter, UploadFile, File
import shutil
import os

from backend.parser.pdf_parser import extract_text_from_pdf

from backend.llms.extractor import (
    extract_contract,
    extract_invoice,
    extract_shipment
)

from backend.audit.audit_engine import AuditEngine
from backend.rag.ingest import create_vector_store
from backend.report.report_generator import generate_report

from backend.database.db import SessionLocal
from backend.database.models import (
    Contract,
    Invoice,
    Shipment,
    AuditResult
)

router = APIRouter()


@router.post("/audit")
async def audit(
    contract: UploadFile = File(...),
    invoice: UploadFile = File(...),
    shipment: UploadFile = File(...)
):

    try:

        os.makedirs("uploads/contracts", exist_ok=True)
        os.makedirs("uploads/invoices", exist_ok=True)
        os.makedirs("uploads/shipments", exist_ok=True)
        os.makedirs("reports", exist_ok=True)

        contract_path = f"uploads/contracts/{contract.filename}"
        invoice_path = f"uploads/invoices/{invoice.filename}"
        shipment_path = f"uploads/shipments/{shipment.filename}"

        files = [
            (contract, contract_path),
            (invoice, invoice_path),
            (shipment, shipment_path)
        ]

        for uploaded_file, path in files:
            with open(path, "wb") as buffer:
                shutil.copyfileobj(uploaded_file.file, buffer)

        create_vector_store(contract_path)

        contract_text = extract_text_from_pdf(contract_path)
        invoice_text = extract_text_from_pdf(invoice_path)
        shipment_text = extract_text_from_pdf(shipment_path)

        contract_data = extract_contract(contract_text)
        invoice_data = extract_invoice(invoice_text)
        shipment_data = extract_shipment(shipment_text)

        db = SessionLocal()

        # -------------------- Contract --------------------

        existing_contract = db.query(Contract).filter(
            Contract.contract_id == contract_data.contract_id
        ).first()

        if not existing_contract:

            db.add(
                Contract(
                    contract_id=contract_data.contract_id,
                    carrier_name=contract_data.carrier_name,
                    origin=contract_data.origin,
                    destination=contract_data.destination,
                    rate_per_kg=contract_data.rate_per_kg,
                    fuel_surcharge=contract_data.fuel_surcharge,
                    gst=contract_data.gst,
                    payment_terms=contract_data.payment_terms,
                    pdf_path=contract_path
                )
            )

            db.commit()

        # -------------------- Invoice --------------------

        existing_invoice = db.query(Invoice).filter(
            Invoice.invoice_number == invoice_data.invoice_number
        ).first()

        if not existing_invoice:

            db.add(
                Invoice(
                    invoice_number=invoice_data.invoice_number,
                    carrier_name=invoice_data.carrier_name,
                    shipment_id=invoice_data.shipment_id,
                    total_amount=invoice_data.total_amount,
                    pdf_path=invoice_path
                )
            )

            db.commit()

        # -------------------- Shipment --------------------

        existing_shipment = db.query(Shipment).filter(
            Shipment.shipment_id == shipment_data.shipment_id
        ).first()

        if not existing_shipment:

            db.add(
                Shipment(
                    shipment_id=shipment_data.shipment_id,
                    carrier_name=shipment_data.carrier_name,
                    origin=shipment_data.origin,
                    destination=shipment_data.destination,
                    actual_weight=shipment_data.actual_weight,
                    pdf_path=shipment_path
                )
            )

            db.commit()

        # -------------------- Audit --------------------

        engine = AuditEngine(
            contract=contract_data,
            invoice=invoice_data,
            shipment=shipment_data
        )

        audit_results = engine.run_audit()
        report_path = f"reports/{invoice_data.invoice_number}_audit_report.pdf"

        generate_report(
            contract=contract_data,
            invoice=invoice_data,
            shipment=shipment_data,
            audit_results=audit_results,
            output_path=report_path
        )

        # Delete old audit results for this invoice

        db.query(AuditResult).filter(
            AuditResult.invoice_number == invoice_data.invoice_number
        ).delete()

        db.commit()

        # -------------------- Save Audit Results --------------------

        for result in audit_results:

            db.add(
                AuditResult(
                    invoice_number=invoice_data.invoice_number,
                    rule=result.get("rule"),
                    status=result.get("status"),
                    expected=str(result.get("expected")),
                    actual=str(result.get("actual")),
                    difference=str(result.get("difference")),
                    message=result.get("message"),
                    ai_explanation=result.get("ai_explanation")
                )
            )

        db.commit()

        db.close()

        return {
            "success": True,
            "message": "Audit completed successfully.",
            "report_path": report_path,
            "contract": contract_data.model_dump(),
            "invoice": invoice_data.model_dump(),
            "shipment": shipment_data.model_dump(),
            "audit_results": audit_results
        }

    except Exception as e:

        return {
            "success": False,
            "message": "Audit failed.",
            "error": str(e)
        }