from pathlib import Path

import yaml
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Mortgage API Emulator")

storage = yaml.safe_load((Path(__file__).parent / "storage.yaml").read_text())
customers = {customer["customer_id"]: customer for customer in storage["customers"]}
properties = {property_record["address"]: property_record for property_record in storage["properties"]}

prechecks = {}


class IdentityRequest(BaseModel):
    customer_id: str


class AffordabilityRequest(BaseModel):
    customer_id: str
    address: str
    loan_amount: float


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/identity-verifications")
def verify_identity(request: IdentityRequest):
    customer = customers.get(request.customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return {
        "customer_id": request.customer_id,
        "verified": customer["identity_verified"],
    }


@app.get("/customers/{customer_id}/income")
def get_income(customer_id: str):
    customer = customers.get(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return {
        "customer_id": customer_id,
        "monthly_income": customer["monthly_income"],
    }


@app.get("/customers/{customer_id}/existing-debt")
def get_existing_debt(customer_id: str):
    customer = customers.get(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return {
        "customer_id": customer_id,
        "monthly_debt": customer["monthly_debt"],
    }


@app.get("/properties/valuation")
def get_property_valuation(address: str):
    property_record = properties.get(address)
    if not property_record:
        raise HTTPException(status_code=404, detail="Property not found")
    return property_record


@app.post("/affordability-calculations")
def calculate_affordability(request: AffordabilityRequest):
    customer = customers.get(request.customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    property_record = properties.get(request.address)
    if not property_record:
        raise HTTPException(status_code=404, detail="Property not found")

    valuation = property_record["valuation"]
    loan_to_value = request.loan_amount / valuation
    estimated_monthly_payment = request.loan_amount * 0.0045
    disposable_income = customer["monthly_income"] - customer["monthly_debt"]
    passed = loan_to_value <= 0.80 and estimated_monthly_payment <= disposable_income

    return {
        "passed": passed,
        "loan_to_value": round(loan_to_value, 4),
        "estimated_monthly_payment": round(estimated_monthly_payment, 2),
        "disposable_income": disposable_income,
        "missing_documents": ["payslip", "bank_statement"] if passed else [],
    }


@app.post("/prechecks")
def save_precheck(request: AffordabilityRequest):
    result = calculate_affordability(request)
    precheck_id = f"PC-{len(prechecks) + 1:03d}"
    prechecks[precheck_id] = {
        "precheck_id": precheck_id,
        "customer_id": request.customer_id,
        "address": request.address,
        "loan_amount": request.loan_amount,
        **result,
    }
    return prechecks[precheck_id]


