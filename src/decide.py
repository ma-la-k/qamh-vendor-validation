from .validators import validate_supplier, norm_tax

def decide(extracted, vendor_matches, previously_approved):
    supplier,reasons,warnings=validate_supplier(extracted)
    matches=[]
    tax=norm_tax(supplier.get("tax_id"))
    for m in vendor_matches:
        matches.append(m)
        if m.get("match_type")=="tax_id":
            status=m.get("status")
            if status=="active": reasons.append("DUPLICATE_TAX_ID")
            elif status=="inactive": reasons.append("REACTIVATE_EXISTING")
            elif status=="blocked": reasons.append("VENDOR_BLOCKED")
        elif m.get("match_type")=="iban": reasons.append("DUPLICATE_IBAN")
        elif m.get("match_type")=="name": warnings.append("POSSIBLE_DUPLICATE_NAME")
    if tax and tax in previously_approved:
        matches.append({"rule":"R10","registration_id":previously_approved[tax]})
        reasons.append("DUPLICATE_IN_BATCH")
    if extracted.get("suspicious_instructions") and "SUSPICIOUS_INSTRUCTION" not in warnings: warnings.append("SUSPICIOUS_INSTRUCTION")
    return ("rejected" if reasons else "approved"), sorted(set(reasons)), sorted(set(warnings)), matches, supplier
