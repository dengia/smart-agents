import json


def _json_result(result):
    if result.isError:
        text = result.content[0].text if result.content else "MCP tool failed"
        raise RuntimeError(text)

    if not result.content:
        return {}

    return json.loads(result.content[0].text)


async def run_mortgage_precheck(
    session,
    customer_id: str,
    property_address: str,
    mortgage_amount: float,
) -> dict:
    # Verify Identity
    identity = _json_result(
        await session.call_tool(
            "verify_identity",
            {"customer_id": customer_id},
        )
    )
    if not identity["verified"]:
        return {
            "passed": False,
            "reason": "Identity not verified",
            "missing_documents": ["identity_document"],
        }

    # Get Income
    income = _json_result(
        await session.call_tool(
            "get_income",
            {"customer_id": customer_id},
        )
    )
    
    # Get Existing Debt
    debt = _json_result(
        await session.call_tool(
            "get_existing_debt",
            {"customer_id": customer_id},
        )
    )
    
    # Get Property Valuation
    valuation = _json_result(
        await session.call_tool(
            "get_property_valuation",
            {"address": property_address},
        )
    )
    
    # Calculate Affordability
    affordability = _json_result(
        await session.call_tool(
            "calculate_affordability",
            {
                "customer_id": customer_id,
                "address": property_address,
                "loan_amount": mortgage_amount,
            },
        )
    )
    
    # Save Precheck
    precheck = _json_result(
        await session.call_tool(
            "save_precheck",
            {
                "customer_id": customer_id,
                "address": property_address,
                "loan_amount": mortgage_amount,
            },
        )
    )
    
    return {
        "identity": identity,
        "income": income,
        "existing_debt": debt,
        "valuation": valuation,
        "affordability": affordability,
        "precheck": precheck,
    }
