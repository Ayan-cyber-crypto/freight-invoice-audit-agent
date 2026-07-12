from backend.llms.schemas import (
    ContractSchema,
    InvoiceSchema,
    ShipmentSchema
)

from backend.utils.database import processed_invoices
from backend.llms.invoice_matcher import is_same_invoice
from backend.utils.normalizer import normalize_invoice_number
from datetime import datetime
from backend.rag.explainer import explain_audit


class AuditEngine:

    def __init__(
        self,
        contract: ContractSchema,
        invoice: InvoiceSchema,
        shipment: ShipmentSchema
    ):
        self.contract = contract
        self.invoice = invoice
        self.shipment = shipment




    def calculate_expected_transport_charge(self):
        if (
            self.contract.rate_per_kg is None
            or self.shipment.actual_weight is None
        ):
            return None

        return (
            self.contract.rate_per_kg *
            self.shipment.actual_weight
        )


    def calculate_expected_fuel_surcharge(self):

        expected_transport = self.calculate_expected_transport_charge()

        if (
            expected_transport is None
            or self.contract.fuel_surcharge is None
        ):
            return None

        return (
            expected_transport *
            self.contract.fuel_surcharge / 100
        )


    def calculate_expected_gst(self):

        expected_transport = self.calculate_expected_transport_charge()
        expected_fuel = self.calculate_expected_fuel_surcharge()

        if (
            expected_transport is None
            or expected_fuel is None
            or self.contract.gst is None
        ):
            return None

        taxable_amount = expected_transport + expected_fuel

        return taxable_amount * self.contract.gst / 100


    # check if the shipment weight in the invoice matches the actual shipment weight

    def check_weight(self):
        if self.invoice.shipment_weight is None:
            return self.create_result(
                rule="Weight Validation",
                status="SKIPPED",
                reason="Shipment weight missing in invoice."
            )

        if self.shipment.actual_weight is None:
            return self.create_result(
                rule="Weight Validation",
                status="SKIPPED",
                reason="Actual shipment weight missing."
            )

        if self.invoice.shipment_weight != self.shipment.actual_weight:

            return self.create_result(
                rule="Weight Validation",
                status="FAILED",
                expected=self.shipment.actual_weight,
                actual=self.invoice.shipment_weight,
                difference=self.invoice.shipment_weight - self.shipment.actual_weight,
                message="Invoice weight does not match shipment weight."
            )

        return self.create_result(
            rule="Weight Validation",
            status="PASSED"
        )


    # check if the transportation charge in the invoice matches the expected charge based on the contract rate and actual shipment weight

    def check_transportation_charge(self):

        if self.contract.rate_per_kg is None:
            return self.create_result(
                rule="Transportation Charge Validation",
                status="SKIPPED",
                reason="Rate per kg is missing in the contract."
            )

        if self.shipment.actual_weight is None:
            return self.create_result(
                rule="Transportation Charge Validation",
                status="SKIPPED",
                reason="Actual shipment weight is missing."
            )

        if self.invoice.transportation_charge is None:
            return self.create_result(
                rule="Transportation Charge Validation",
                status="SKIPPED",
                reason="Transportation charge is missing in the invoice."
            )

        expected_charge = self.calculate_expected_transport_charge()

        actual_charge = self.invoice.transportation_charge

        if round(expected_charge, 2) != round(actual_charge, 2):
            return self.create_result(
                rule="Transportation Charge Validation",
                status="FAILED",
                expected=round(expected_charge, 2),
                actual=actual_charge,
                difference=round(actual_charge - expected_charge, 2),
                message="Transportation charge does not match the contracted rate."
            )

        return self.create_result(
            rule="Transportation Charge Validation",
            status="PASSED"
        )
    

    # check if the fuel surcharge in the invoice matches the expected surcharge based on the contract fuel surcharge percentage and transportation charge

    def check_fuel_surcharge(self):

        expected_fuel = self.calculate_expected_fuel_surcharge()

        actual_fuel = self.invoice.fuel_surcharge

        if round(expected_fuel, 2) != round(actual_fuel, 2):

            return {
                "rule": "Fuel Surcharge Validation",
                "status": "FAILED",
                "expected": round(expected_fuel, 2),
                "actual": actual_fuel,
                "difference": round(actual_fuel - expected_fuel, 2),
                "message": "Fuel surcharge does not match the contract."
            }

        return {
            "rule": "Fuel Surcharge Validation",
            "status": "PASSED"
        }
    


    # check if the GST in the invoice matches the expected GST based on the contract GST percentage and taxable amount (transportation charge + fuel surcharge)

    def check_gst(self):
        if self.contract.gst is None:
            return self.create_result(
                rule="GST Validation",
                status="SKIPPED",
                reason="GST percentage is missing in the contract."
            )

        if self.contract.rate_per_kg is None:
            return self.create_result(
                rule="GST Validation",
                status="SKIPPED",
                reason="Rate per kg is missing in the contract."
            )

        if self.shipment.actual_weight is None:
            return self.create_result(
                rule="GST Validation",
                status="SKIPPED",
                reason="Actual shipment weight is missing."
            )

        if self.invoice.gst is None:
            return self.create_result(
                rule="GST Validation",
                status="SKIPPED",
                reason="GST amount is missing in the invoice."
            )

        
        expected_gst = self.calculate_expected_gst()

        actual_gst = self.invoice.gst

        if round(expected_gst, 2) != round(actual_gst, 2):

            return self.create_result(
                rule="GST Validation",
                status="FAILED",
                expected=round(expected_gst, 2),
                actual=actual_gst,
                difference=round(actual_gst - expected_gst, 2),
                message="GST amount does not match the contract."
            )

        return self.create_result(
            rule="GST Validation",
            status="PASSED"
        )
    

    # check if the carrier names in the contract, invoice, and shipment match
    

    def check_carrier(self):
        if self.contract.carrier_name is None:
            return self.create_result(
                rule="Carrier Validation",
                status="SKIPPED",
                reason="Carrier name missing in contract."
            )

        if self.invoice.carrier_name is None:
            return self.create_result(
                rule="Carrier Validation",
                status="SKIPPED",
                reason="Carrier name missing in invoice."
            )

        if self.shipment.carrier_name is None:
            return self.create_result(
                rule="Carrier Validation",
                status="SKIPPED",
                reason="Carrier name missing in shipment."
            )

        contract_carrier = self.contract.carrier_name.strip().lower()
        invoice_carrier = self.invoice.carrier_name.strip().lower()
        shipment_carrier = self.shipment.carrier_name.strip().lower()

        if (
            contract_carrier != invoice_carrier
            or contract_carrier != shipment_carrier
        ):
            return self.create_result(
                rule="Carrier Validation",
                status="FAILED",
                expected=self.contract.carrier_name,
                actual={
                    "invoice": self.invoice.carrier_name,
                    "shipment": self.shipment.carrier_name
                },
                message="Carrier names do not match."
            )

        return self.create_result(
            rule="Carrier Validation",
            status="PASSED"
        )
    
    # check if the origin and destination in the contract, invoice, and shipment match

    def check_origin_destination(self):
        required_fields = [
            self.contract.origin,
            self.contract.destination,
            self.invoice.origin,
            self.invoice.destination,
            self.shipment.origin,
            self.shipment.destination
        ]

        if any(field is None for field in required_fields):
            return self.create_result(
                rule="Origin & Destination Validation",
                status="SKIPPED",
                reason="Origin or destination is missing in one or more documents."
            )

        contract_origin = self.contract.origin.strip().lower()
        invoice_origin = self.invoice.origin.strip().lower()
        shipment_origin = self.shipment.origin.strip().lower()

        contract_destination = self.contract.destination.strip().lower()
        invoice_destination = self.invoice.destination.strip().lower()
        shipment_destination = self.shipment.destination.strip().lower()

        if (
            contract_origin != invoice_origin
            or contract_origin != shipment_origin
            or contract_destination != invoice_destination
            or contract_destination != shipment_destination
        ):

            return self.create_result(
                rule="Origin & Destination Validation",
                status="FAILED",
                expected={
                    "origin": self.contract.origin,
                    "destination": self.contract.destination
                },
                actual={
                    "invoice_origin": self.invoice.origin,
                    "invoice_destination": self.invoice.destination,
                    "shipment_origin": self.shipment.origin,
                    "shipment_destination": self.shipment.destination
                },
                message="Origin or destination does not match."
            )

        return self.create_result(
            rule="Origin & Destination Validation",
            status="PASSED"
        )


    # check if the transportation charge in the invoice meets the minimum charge specified in the contract

    def check_minimum_charge(self):
        if self.contract.minimum_charge is None:
            return self.create_result(
                rule="Minimum Charge Validation",
                status="SKIPPED",
                reason="Minimum charge not available in contract."
            )

        expected_charge = self.calculate_expected_transport_charge()

        if expected_charge is None:
            return self.create_result(
                rule="Minimum Charge Validation",
                status="SKIPPED",
                reason="Unable to calculate transportation charge."
            )

        if self.invoice.transportation_charge is None:
            return self.create_result(
                rule="Minimum Charge Validation",
                status="SKIPPED",
                reason="Transportation charge missing in invoice."
            )

        expected_billable_charge = max(
            expected_charge,
            self.contract.minimum_charge
        )

        actual_charge = self.invoice.transportation_charge

        if round(expected_billable_charge, 2) != round(actual_charge, 2):
            return self.create_result(
                rule="Minimum Charge Validation",
                status="FAILED",
                expected=round(expected_billable_charge, 2),
                actual=actual_charge,
                difference=round(actual_charge - expected_billable_charge, 2),
                message="Minimum charge rule violated."
            )

        return self.create_result(
            rule="Minimum Charge Validation",
            status="PASSED"
        )
    

    # check if the invoice number has already been processed to avoid duplicates

    def check_duplicate_invoice(self):
        if self.invoice.invoice_number is None:
            return self.create_result(
                rule="Duplicate Invoice Validation",
                status="SKIPPED",
                reason="Invoice number is missing."
            )

        current_invoice = normalize_invoice_number(
            self.invoice.invoice_number
        )

        for old_invoice in processed_invoices:
            normalized_old = normalize_invoice_number(old_invoice)

            # Exact match after normalization
            if current_invoice == normalized_old:
                return self.create_result(
                    rule="Duplicate Invoice Validation",
                    status="FAILED",
                    actual=self.invoice.invoice_number,
                    message="Duplicate invoice detected."
                )

            # Semantic match using LLM
            if is_same_invoice(self.invoice.invoice_number, old_invoice):
                return self.create_result(
                    rule="Duplicate Invoice Validation",
                    status="FAILED",
                    actual=self.invoice.invoice_number,
                    message="Duplicate invoice detected (LLM matched)."
                )

        return self.create_result(
            rule="Duplicate Invoice Validation",
            status="PASSED"
        )
    

    def calculate_delay_days(self):
        if (
            self.shipment.dispatch_date is None
            or self.shipment.delivery_date is None
            or self.contract.expected_delivery_days is None
        ):
            return None

        dispatch = datetime.strptime(
            self.shipment.dispatch_date,
            "%d %B %Y"
        )

        delivery = datetime.strptime(
            self.shipment.delivery_date,
            "%d %B %Y"
        )

        actual_days = (delivery - dispatch).days

        delay = actual_days - self.contract.expected_delivery_days

        return max(delay, 0)

    def check_late_delivery_penalty(self):
        delay = self.calculate_delay_days()

        if delay is None:
            return self.create_result(
                rule="Late Delivery Penalty",
                status="SKIPPED",
                reason="Unable to calculate delay."
            )

        expected_penalty = (
            delay *
            self.contract.late_delivery_penalty
        )

        actual_penalty = (
            self.invoice.late_delivery_penalty or 0
        )

        if round(expected_penalty, 2) != round(actual_penalty, 2):
            return self.create_result(
                rule="Late Delivery Penalty",
                status="FAILED",
                expected=expected_penalty,
                actual=actual_penalty,
                difference=actual_penalty - expected_penalty,
                message="Incorrect late delivery penalty."
            )

        return self.create_result(
            rule="Late Delivery Penalty",
            status="PASSED"
        )

    # create a result dictionary for the audit check
    

    def create_result(
        self,
        rule,
        status,
        expected=None,
        actual=None,
        difference=None,
        reason=None,
        message=None
    ):
        result = {
            "rule": rule,
            "status": status
        }

        if expected is not None:
            result["expected"] = expected

        if actual is not None:
            result["actual"] = actual

        if difference is not None:
            result["difference"] = difference

        if reason is not None:
            result["reason"] = reason

        if message is not None:
            result["message"] = message

        return result

    # run all audit checks and return the results


    def run_audit(self):

        audit_results = []

        audit_results.append(self.check_weight())

        audit_results.append(self.check_transportation_charge())

        audit_results.append(self.check_fuel_surcharge())

        audit_results.append(self.check_gst())

        audit_results.append(self.check_carrier())

        audit_results.append(self.check_origin_destination())

        audit_results.append(self.check_minimum_charge())

        audit_results.append(self.check_duplicate_invoice())

        audit_results.append(self.check_late_delivery_penalty())

        for result in audit_results:

            if result["status"] == "FAILED":

                result["ai_explanation"] = explain_audit(result)

            elif result["status"] == "PASSED":

                result["ai_explanation"] = (
                    "No discrepancy found. The invoice complies with the contract."
                )

            else:

                result["ai_explanation"] = (
                    "Validation could not be performed because required information is missing."
                )

        return audit_results


