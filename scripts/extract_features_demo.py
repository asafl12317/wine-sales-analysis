"""How wine features are extracted from Hebrew product names. Demo on 10 invented names.

Usage: python3 scripts/extract_features_demo.py
The real names are not public. The real script has the same structure and a few extra
rules for specific product names. Its result, without names, is data/product_features.csv

Rule for every feature: if the name does not say it, the value is "unknown". No guessing.
"""
import re

# Rules run top to bottom and the first match wins, so the order matters.
COLOR_RULES = [
    # 1. the color is written in the name
    ("rose", r"רוזה|רוז(?=\s|$)"),
    ("white", r"לבן"),
    ("red", r"אדום"),
    # 2. a grape or a region that is made in one color only
    ("white", r"שרדונה|סוביניון בלאן|פינו גרי?ג|שבלי"),
    ("red", r"קברנה|מרלו|סירה|קיאנטי|ברונלו"),
]
SWEETNESS_RULES = [
    # "semi" first: the word "dry" also appears inside "semi-dry".
    # The system cuts long names, so a cut "dry" at the end of a name counts too.
    ("semi-dry", r"חצי\s*(יבש|יב?$)"),
    ("semi-sweet", r"חצי\s*מתוק"),
    ("dry", r"יבש|\sיב?$|ברוט"),
    ("sweet", r"מתוק|קינוח"),
]
SPARKLING = r"מבעבע|פרוסקו|קאווה|שמפני|ברוט"

EXAMPLES = [
    ("יקב הדגמה לבן יבש", "Demo Winery white dry"),
    ("יקב הדגמה אדום חצי יבש", "Demo Winery red semi-dry"),
    ("יקב הדגמה רוזה חצי מתוק", "Demo Winery rosé semi-sweet"),
    ("כרם לדוגמה שרדונה יבש", "Example Vineyard Chardonnay dry"),
    ("כרם לדוגמה קברנה סוביניון", "Example Vineyard Cabernet Sauvignon"),
    ("כרם לדוגמה קברנה סוביניון רוזה יבש", "Example Vineyard Cabernet Sauvignon rosé dry"),
    ("בועות ניסיון פרוסקו לבן ברוט", "Test Bubbles Prosecco white brut"),
    ("בועות ניסיון רוזה מבעבע חצי י", "Test Bubbles rosé sparkling semi-d (cut by the system)"),
    ("יקב הדגמה אדום מיושן בחבית יב", "Demo Winery red barrel aged dr (cut by the system)"),
    ("יקב הדגמה סדרת הבית", "Demo Winery house series"),
]


def first_match(rules, name):
    return next((value for value, pattern in rules if re.search(pattern, name)), "unknown")


def extract(name):
    name = name.strip()
    return (first_match(COLOR_RULES, name), first_match(SWEETNESS_RULES, name),
            "sparkling" if re.search(SPARKLING, name) else "still")


if __name__ == "__main__":
    for name, english in EXAMPLES:
        print(f"{english:<58} {' | '.join(extract(name))}")
