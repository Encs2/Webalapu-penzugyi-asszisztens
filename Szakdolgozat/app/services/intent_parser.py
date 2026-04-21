import re

def parse_intent(message: str):
    msg = message.lower().strip()

    
    if any(phrase in msg for phrase in [
        "what does the package include",
        "what does it include",
        "what is included",
        "tell me more about the package",
        "package details",
        "what benefits does it have",
        "what's inside the package",
        "what does this package offer"
    ]):
        return {"intent": "get_package_details"}

    
    if any(word in msg for word in ["income", "salary", "earn", "monthly income"]):
        nums = re.findall(r"\d[\d\s]*", msg)
        if nums:
            amount = int(nums[0].replace(" ", ""))
            return {"intent": "update_income", "amount": amount}

    
    if any(word in msg for word in ["spent", "expense", "i spent", "i paid"]):
        nums = re.findall(r"\d[\d\s]*", msg)
        if nums:
            amount = int(nums[0].replace(" ", ""))
            categories = ["food", "entertainment", "transport", "shopping", "travel", "other"]
            for cat in categories:
                if cat in msg:
                    return {"intent": "add_expense", "amount": amount, "category": cat}
            return {"intent": "add_expense", "amount": amount, "category": "other"}

    
    if any(word in msg for word in ["recommend", "package", "suggest a package"]):
        return {"intent": "get_recommendation"}

    
    if any(word in msg for word in ["balance", "how much money", "remaining money"]):
        return {"intent": "get_balance"}

    
    if any(word in msg for word in ["monthly spending", "monthly summary", "spending summary"]):
        return {"intent": "get_monthly_summary"}

    
    return {"intent": "general"}
