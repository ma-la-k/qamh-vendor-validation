
import re
from difflib import SequenceMatcher

ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")

BANK_CODES = {
    "0011": "Delta Commercial Bank",
    "0023": "Nile Capital Bank",
    "0037": "Cairo Trade Bank",
    "0042": "Suez Union Bank",
    "0056": "Alexandria Gulf Bank",
    "0068": "Misr Heritage Bank",
}

OFFICES = {
    "cairo", "giza", "alexandria", "10th of ramadan",
    "6th of october", "obour", "sadat city", "badr city",
    "mansoura", "tanta", "zagazig", "ismailia", "port said",
    "suez", "damietta", "fayoum", "beni suef", "minya",
    "assiut", "sohag", "kafr el sheikh"
}

FREE_DOMAINS = {"gmail.com", "yahoo.com", "hotmail.com", "outlook.com"}

REQUIRED = [
    "legal_name", "tax_id", "cr_number", "cr_office", "category",
    "city", "governorate", "contact_name", "contact_mobile",
    "contact_email", "bank_name", "iban"
]


def digits(value):
    return (value or "").translate(ARABIC_DIGITS)


def norm_tax(value):
    value = digits(value or "")
    return re.sub(r"[\s-]", "", value)


def norm_iban(value):
    return re.sub(r"\s+", "", (value or "")).upper()


def norm_mobile(value):
    x = re.sub(r"[\s-]", "", digits(value or ""))

    if x.startswith("0020"):
        x = "+20" + x[4:]

    if x.startswith("+20"):
        return x

    if len(x) == 11 and x.startswith("0"):
        return "+20" + x[1:]

    return x


def iban_valid(value):
    x = norm_iban(value)

    if not re.fullmatch(r"EG\d{27}", x):
        return False

    moved = x[4:] + x[:4]
    converted = moved.replace("E", "14").replace("G", "16")

    try:
        return int(converted) % 97 == 1
    except ValueError:
        return False

def normalize_cr_number(value):
    x = digits(value or "").strip()
    x = re.sub(r"^no\.?\s*", "", x, flags=re.IGNORECASE)
    x = re.sub(r"\s*\([^)]*\)\s*$", "", x)
    return re.sub(r"\s+", "", x)


def normalize_office(value):
    x = (value or "").strip().lower()
    x = re.sub(r"\s+", " ", x)
    x = re.sub(r"\s+registry\s+office$", "", x)
    return x.strip(" ,.-")


def normalize_bank_name(value):
    x = (value or "").strip().lower()
    x = re.sub(r"\s+", " ", x)

    # Remove branch details after the bank name.
    x = re.split(r"\s*,\s*", x, maxsplit=1)[0]
    x = re.sub(r"\s+branch$", "", x).strip()

    return x


def name_key(value):
    x = (value or "").lower().replace("&", " and ")
    x = re.sub(r"[^a-z0-9\s]", " ", x)

    remove = {
        "sae", "llc", "co", "company", "trading",
        "for", "el", "al", "and"
    }

    return " ".join(word for word in x.split() if word not in remove)


def name_match(a, b):
    x, y = name_key(a), name_key(b)
    return bool(
        x and y and
        (x == y or SequenceMatcher(None, x, y).ratio() >= 0.90)
    )


def validate_supplier(s):
    reasons = []
    warnings = []
    normalized = dict(s)

    # R1: Required fields
    for field in REQUIRED:
        if not str(s.get(field) or "").strip():
            reasons.append(f"MISSING_FIELD:{field}")

    # R2: Tax ID must be exactly 9 digits after removing spaces and dashes.
    tax = norm_tax(s.get("tax_id"))
    normalized["tax_id"] = tax or None

    if not re.fullmatch(r"\d{9}", tax):
        reasons.append("TAX_ID_INVALID")

    # R3: Commercial register number and office.
    cr = normalize_cr_number(s.get("cr_number"))
    office = normalize_office(s.get("cr_office"))

    if not (4 <= len(cr) <= 6 and cr.isdigit() and office in OFFICES):
        reasons.append("CR_INVALID")

    # R4 and R5: IBAN format/check, then bank code.
    iban = norm_iban(s.get("iban"))
    normalized["iban"] = iban or None

    if not iban_valid(iban):
        reasons.append("IBAN_INVALID")
    else:
        bank_code = iban[4:8]
        expected_bank = BANK_CODES.get(bank_code, "")
        actual_bank = normalize_bank_name(s.get("bank_name"))

        if not expected_bank or actual_bank != expected_bank.lower():
            reasons.append("BANK_NAME_MISMATCH")

    # R6a: Egyptian mobile number.
    mobile = norm_mobile(s.get("contact_mobile"))
    normalized["contact_mobile"] = mobile or None

    if not re.fullmatch(r"\+20(10|11|12|15)\d{8}", mobile):
        reasons.append("MOBILE_INVALID")

    # R6b and R6c: Email format and free email domain.
    email = (s.get("contact_email") or "").strip()

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        reasons.append("EMAIL_INVALID")
    elif email.rsplit("@", 1)[1].lower() in FREE_DOMAINS:
        warnings.append("FREE_EMAIL_DOMAIN")

    # R7: Supported supplier categories only.
    if (s.get("category") or "").strip().lower() not in {
        "raw_materials", "packaging"
    }:
        reasons.append("OUT_OF_SCOPE_CATEGORY")

    # Products are optional and the required output format uses short text.
    products = s.get("products")
    if isinstance(products, list):
        normalized["products"] = ", ".join(str(item) for item in products)
    elif products is None:
        normalized["products"] = None

    # R8: Unresolved conflicts.
    for conflict in s.get("conflicts", []):
        if isinstance(conflict, dict):
            field = conflict.get("field", "unknown")
        else:
            field = getattr(conflict, "field", "unknown")

        reasons.append("INCONSISTENT_DATA:" + str(field))

    # R11: Suspicious instructions.
    if s.get("suspicious_instructions"):
        warnings.append("SUSPICIOUS_INSTRUCTION")

    return normalized, reasons, warnings
