from fastapi import APIRouter, UploadFile, File
import os
import shutil

router = APIRouter()

# Create upload folders if they don't exist
os.makedirs("uploads/contracts", exist_ok=True)
os.makedirs("uploads/invoices", exist_ok=True)
os.makedirs("uploads/shipments", exist_ok=True)


@router.post("/upload")
async def upload_files(
    contract: UploadFile = File(...),
    invoice: UploadFile = File(...),
    shipment: UploadFile = File(...)
):

    contract_path = f"uploads/contracts/{contract.filename}"
    invoice_path = f"uploads/invoices/{invoice.filename}"
    shipment_path = f"uploads/shipments/{shipment.filename}"

    with open(contract_path, "wb") as buffer:
        shutil.copyfileobj(contract.file, buffer)

    with open(invoice_path, "wb") as buffer:
        shutil.copyfileobj(invoice.file, buffer)

    with open(shipment_path, "wb") as buffer:
        shutil.copyfileobj(shipment.file, buffer)

    return {
        "message": "Files uploaded successfully"
    }