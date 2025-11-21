import json
from typing import Dict, Any, List


def load_prices() -> Dict[str, Dict[str, float]]:
    """Load baseline price data from JSON."""
    with open("data/price_baseline.json", encoding="utf-8") as f:
        return json.load(f)


def normalise_name(name: str) -> str:
    """Convert product name to a standard form for lookup."""
    return name.strip().lower()


def get_known_products() -> List[str]:
    """Return a sorted list of known product names."""
    data = load_prices()
    return sorted(list(data.keys()))


def analyse_price(product_name: str, offered_price: float) -> Dict[str, Any]:
    """
    Compare the offered price with baseline min/max
    and classify it as fair, overpriced, or suspiciously low.
    """
    data = load_prices()
    key = normalise_name(product_name)

    if key not in data:
        return {
            "found": False,
            "status": "unknown_product",
            "title": "Product not found",
            "message": (
                "This product is not yet in the AI Market Buddy database.\n\n"
                "You can try a more general name (e.g., 'maize flour (2kg)' "
                "instead of brand name), or suggest it as a new item to add."
            ),
            "recommended_min": None,
            "recommended_max": None
        }

    min_p = data[key]["min"]
    max_p = data[key]["max"]

    # Define thresholds
    too_low_threshold = min_p * 0.7   # 30% below minimum = suspiciously low
    fair_low = min_p
    fair_high = max_p
    extreme_overprice_threshold = max_p * 1.5  # 50% above max = very overpriced

    # Case 1: Very cheap = probably a scam
    if offered_price < too_low_threshold:
        return {
            "found": True,
            "status": "too_low_suspicious",
            "title": "Suspiciously low price",
            "message": (
                "This price is far below the normal market range.\n\n"
                "- It could be a scam, a stolen item, or a fake product.\n"
                "- Beware of paying upfront."
            ),
            "recommended_min": min_p,
            "recommended_max": max_p
        }

    # Case 2: Normal / Fair price
    if fair_low <= offered_price <= fair_high:
        return {
            "found": True,
            "status": "fair",
            "title": "Fair market price",
            "message": (
                "This price is within the common Kenyan market range.\n"
                "It looks fair for this product."
            ),
            "recommended_min": min_p,
            "recommended_max": max_p
        }

    # Case 3: Very expensive
    if offered_price > extreme_overprice_threshold:
        return {
            "found": True,
            "status": "extreme_overprice",
            "title": "Heavily overpriced",
            "message": (
                "This price is very high compared to the normal range.\n"
                "- You are likely being overcharged.\n"
                "- Consider finding another seller."
            ),
            "recommended_min": min_p,
            "recommended_max": max_p
        }

    # Case 4: Slightly expensive
    if offered_price > fair_high:
        return {
            "found": True,
            "status": "overpriced",
            "title": "Above normal market range",
            "message": (
                "This price is higher than what people usually pay.\n"
                "- Try negotiating or check another shop."
            ),
            "recommended_min": min_p,
            "recommended_max": max_p
        }

    # If nothing else matches
    return {
        "found": True,
        "status": "uncertain",
        "title": "Unclear market signal",
        "message": "Compare with 2–3 more sellers to be safe.",
        "recommended_min": min_p,
        "recommended_max": max_p
    }
