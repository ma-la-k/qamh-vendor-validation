import csv
from pathlib import Path
from .validators import norm_tax, norm_iban, name_match

def lookup_vendor(tax_id, iban, name, csv_path="data/vendor_master.csv"):
    matches=[]
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        for row in reader:
            # Column names are read from the supplied starter CSV.
            vals={str(k).strip().lower(): (v or "").strip() for k,v in row.items()}
            vid=vals.get("vendor_id", "")
            legal=vals.get("legal_name", "")
            status=vals.get("status", "").lower()
            vt=norm_tax(vals.get("tax_id", ""))
            vi=norm_iban(vals.get("iban", ""))
            if tax_id and norm_tax(tax_id)==vt: matches.append({"rule":"R9","vendor_id":vid,"status":status,"match_type":"tax_id"})
            elif iban and norm_iban(iban)==vi and norm_tax(tax_id)!=vt: matches.append({"rule":"R9d","vendor_id":vid,"status":status,"match_type":"iban"})
            elif name and name_match(name,legal) and norm_tax(tax_id)!=vt: matches.append({"rule":"R9e","vendor_id":vid,"status":status,"match_type":"name"})
    return matches
