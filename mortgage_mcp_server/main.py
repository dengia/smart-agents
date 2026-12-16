import os

import httpx
from mcp.server.fastmcp import FastMCP

API_URL = os.getenv("MORTGAGE_API_URL", "http://127.0.0.1:8000")
mcp = FastMCP("mortgage-mcp")


async def api_request(method: str, path: str, **kwargs):
    async with httpx.AsyncClient(base_url=API_URL) as client:
        response = await client.request(method, path, **kwargs)
        response.raise_for_status()
        return response.json()


@mcp.tool()
async def verify_identity(customer_id: str) -> dict:
    return await api_request("POST", "/identity-verifications", json={"customer_id": customer_id})


@mcp.tool()
async def get_income(customer_id: str) -> dict:
    return await api_request("GET", f"/customers/{customer_id}/income")


@mcp.tool()
async def get_existing_debt(customer_id: str) -> dict:
    return await api_request("GET", f"/customers/{customer_id}/existing-debt")


@mcp.tool()
async def get_property_valuation(address: str) -> dict:
    return await api_request("GET", "/properties/valuation", params={"address": address})


@mcp.tool()
async def calculate_affordability(
    customer_id: str,
    address: str,
    loan_amount: float,
) -> dict:
    return await api_request(
        "POST",
        "/affordability-calculations",
        json={
            "customer_id": customer_id,
            "address": address,
            "loan_amount": loan_amount,
        },
    )


@mcp.tool()
async def save_precheck(
    customer_id: str,
    address: str,
    loan_amount: float,
) -> dict:
    return await api_request(
        "POST",
        "/prechecks",
        json={
            "customer_id": customer_id,
            "address": address,
            "loan_amount": loan_amount,
        },
    )


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
