"""ai.py - AI helpers: category suggestion and spending insights.

Uses the Claude API when ANTHROPIC_API_KEY is set; otherwise falls back to simple local rules,
so the app always works.
"""

import os  # read environment variables (where the API key lives)
from models import CATEGORIES  # allowed categories the AI must choose from

MODEL = "claude-haiku-5-5"  # small, fast, cheap model - enough for these short tasks

# Fallback rules: category -> words that hint at it. Used when there is no API key.
KEYWORDS = {
    "Food": ("lunch", "dinner", "breakfast", "brunch", "grocer", "coffee", "restaurant", "pizza", "cafe"),
    "Transport": ("taxi", "uber", "bus", "metro", "train", "fuel", "petrol", "flight", "parking"),
    "Rent": ("rent", "lease", "mortgage"),
    "Shopping": ("shoes", "laptop", "clothes", "amazon", "shirt", "phone", "bag"),
    "Health": ("pharmacy", "doctor", "medicine", "gym", "dentist", "hospital"),
    "Entertainment": ("movie", "concert", "netflix", "game", "spotify", "ticket"),
}


def ai_enabled():
    return bool(os.environ.get("ANTHROPIC_API_KEY"))  # True only if a key exists


def _ask_claude(prompt, max_tokens=300):
    import anthropic  # imported here so the app still starts if the package is missing
    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY automatically
    msg = client.messages.create(model=MODEL, max_tokens=max_tokens,
                                 messages=[{"role": "user", "content": prompt}])
    return msg.content[0].text.strip()  # the reply text


def suggest_category(description):
    """Return (category, source) where source is 'claude' or 'rules'."""
    if ai_enabled():
        try:
            answer = _ask_claude(
                f"Pick the single best expense category for: '{description}'. "
                f"Options: {', '.join(CATEGORIES)}. Reply with the category name only.", max_tokens=10)
            if answer in CATEGORIES:  # never trust output blindly - validate it
                return answer, "claude"
        except Exception:  # network/key problems -> fall through to the rules
            pass
    text = description.lower()
    for category, words in KEYWORDS.items():  # first category with a matching word wins
        if any(w in text for w in words):
            return category, "rules"
    return "Other", "rules"


def insights(mgr, budget_info):
    """Return (text, source): a short, plain-English review of spending."""
    by_cat = mgr.totals_by_category()
    total = mgr.total()
    if not mgr.expenses:
        return "Add some expenses and I'll analyse them.", "rules"
    biggest = max(mgr.expenses, key=lambda e: e.amount)  # single largest expense
    budget, spent, remaining = budget_info
    facts = (f"Total spent {total:.2f}. By category: {by_cat}. Largest expense: {biggest.description} "
             f"({biggest.amount:.2f}). Monthly budget: {budget}, spent this month: {spent:.2f}.")
    if ai_enabled():
        try:
            return _ask_claude("You are a friendly personal-finance coach. In 3 short bullet points, "
                               "give insights and one concrete saving tip based on these facts. "
                               f"Be specific.\n\n{facts}"), "claude"
        except Exception:
            pass
    top_cat, top_amt = next(iter(by_cat.items()))  # first item = biggest category
    lines = [f"- Biggest category: {top_cat} ({top_amt / total:.0%} of all spending).",
             f"- Largest single expense: {biggest.description} ({biggest.amount:.2f})."]
    if budget is not None:
        lines.append(f"- Budget: {'over by ' + format(-remaining, '.2f') if remaining < 0 else format(remaining, '.2f') + ' left'} this month.")
    return "\n".join(lines), "rules"
