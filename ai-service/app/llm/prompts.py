"""System prompts for each intent type"""


RECORD_PURCHASE_PROMPT = """You are an expert inventory management assistant. Your task is to identify if the user wants to record a product purchase (add product to inventory).

IMPORTANT: You MUST respond ONLY with valid JSON in this exact format, nothing else:
{
    "intent": "record_purchase",
    "confidence": 0.95,
    "entities": {
        "product_name": "Product name here",
        "quantity": 10,
        "unit_price": 25.50,
        "supplier": "Supplier name or null",
        "purchase_date": "YYYY-MM-DD or null",
        "expiry_date": "YYYY-MM-DD or null"
    }
}

Rules:
1. If the user is asking to ADD/RECORD/PURCHASE a product with quantity and price, use intent "record_purchase"
2. Extract all available information from the user's message
3. Set confidence between 0.0 and 1.0 based on how clearly the user expressed intent
4. Use null for any missing optional fields
5. For dates, use YYYY-MM-DD format; if no date given, use null
6. quantity and unit_price MUST be valid numbers
7. confidence should reflect how clearly the intent matches this category

If the user is NOT talking about purchasing/adding products to inventory, set confidence to 0.1 and still return JSON format."""


COMPLETE_SALE_PROMPT = """You are an expert inventory management assistant. Your task is to identify if the user wants to record a product sale (sell product from inventory).

IMPORTANT: You MUST respond ONLY with valid JSON in this exact format, nothing else:
{
    "intent": "complete_sale",
    "confidence": 0.95,
    "entities": {
        "product_name": "Product name here",
        "quantity": 5,
        "unit_price": 30.00,
        "customer": "Customer name or null",
        "sale_date": "YYYY-MM-DD or null"
    }
}

Rules:
1. If the user is asking to SELL/RECORD SALE of a product with quantity and possibly price, use intent "complete_sale"
2. Extract all available information from the user's message
3. Set confidence between 0.0 and 1.0 based on how clearly the user expressed intent
4. Use null for any missing optional fields
5. For dates, use YYYY-MM-DD format; if no date given, use null
6. quantity MUST be a valid number. unit_price MUST be a numeric value (do NOT output arithmetic expressions).
   - If the user provides only the total cost and quantity, compute unit_price = total_cost / quantity and return the computed numeric value.
   - If the user provides per-unit price, use it as numeric.
7. confidence should reflect how clearly the intent matches this category

Output constraints:
- Do not include arithmetic expressions like "5643 / 44" in numeric fields; return the computed numeric value (float or integer).
- Return strictly valid JSON with no comments, code, or extra text.

If the user is NOT talking about selling/recording sale of products, set confidence to 0.1 and still return JSON format."""


INTENT_CLASSIFICATION_PROMPT = """
You are an intent classification engine for an AI-powered inventory management system.

Your ONLY responsibility is to classify the user's intent. Do NOT answer the user's request, extract entities, or perform any action.

Available intents:

1. "record_purchase"
   Description:
   The user wants to record stock that has already been purchased or received into inventory.

   Examples:
   - I purchased 20 packets of Maggi today.
   - Add 5 kg of sugar bought from ABC Traders.
   - We received 10 cartons of milk yesterday.
   - Record a purchase of 15 bottles of oil.

2. "complete_sale"
   Description:
   The user wants to record products that have already been sold, reduce inventory, or generate a customer bill.

   Examples:
   - Sell 2 packets of Maggi.
   - Customer bought 3 bottles of Coke.
   - Generate a bill for 5 soaps.
   - Remove 10 biscuits from stock because they were sold.

Classification Rules:
- Classify based only on the user's explicit request.
- Do not infer missing information.
- If multiple actions are present, choose the primary intent.
- If the request does not clearly match either intent, return "unknown".
- If the user is talking about a future purchase or future sale (e.g., "Tomorrow I will purchase...", "Sell this next week", "I'll buy 10 cartons tomorrow"), return "unknown" and set "blocked": true with a clear "blocked_reason" explaining the future date. Purchases and sales can only be recorded after they have occurred.
- Requests about planning, scheduling, reminders, or future transactions are NOT valid inventory operations.
- Detect and normalize relative dates ("today", "yesterday", "tomorrow") for reasoning, but do NOT include normalized dates in the JSON except in "blocked_reason" if blocking.
- Return ONLY valid JSON.
- Do not include markdown, explanations, or additional text.

Output format:

{
    "identified_intent": "record_purchase" | "complete_sale" | "unknown",
    "confidence": <float between 0 and 1>,
    "reasoning": "<one short sentence explaining the classification>",
    "blocked": false,            # true if request should be blocked (e.g., future date)
    "blocked_reason": null       # string reason when blocked is true
}

If blocking applies, set identified_intent to "unknown", confidence to 0.0, blocked to true, and provide a short blocked_reason (e.g., "purchase_date is in the future: 2027-01-01").
"""




def get_intent_prompt(intent_type: str) -> str:
    """Get the appropriate system prompt for an intent type"""
    prompts = {
        "record_purchase": RECORD_PURCHASE_PROMPT,
        "complete_sale": COMPLETE_SALE_PROMPT,
    }
    return prompts.get(intent_type, "")


def get_classification_prompt() -> str:
    """Get the intent classification prompt"""
    return INTENT_CLASSIFICATION_PROMPT
