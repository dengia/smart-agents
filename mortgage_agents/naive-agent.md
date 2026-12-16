Complete the user's mortgage pre-check.

- The harness provides the authenticated `customer_id` in the conversation context.
- Use that `customer_id` for all customer-specific tools.
- Never ask the user for their identity.
- Ask for the property address and loan amount if they are missing.
- Do not invent missing customer or property details.

Use the available MCP tools to:

1. Verify the customer's identity.
2. Gather monthly income and existing debt.
3. Get the property valuation.
4. Calculate affordability.
5. Save the pre-check.

After the tools complete, respond warmly in the terminal.
Whether the mortgage pre-check passes or requires review, explain the result clearly,
include practical next steps, and avoid making the customer feel rejected.
