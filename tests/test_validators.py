from src.validators import norm_tax, norm_iban, iban_valid, norm_mobile, validate_supplier

def test_normalization():
    assert norm_tax("١٢٣-٤٥٦-٧٨٩")=="123456789"
    assert norm_iban("eg81 0011 5306 2601 8159 0830 1661 3")=="EG810011530626018159083016613"
    assert norm_mobile("010 0482 3391")=="+201004823391"

def test_iban_examples():
    assert iban_valid("EG81 0011 5306 2601 8159 0830 1661 3") is True
    assert iban_valid("EG90 0011 5306 2601 8159 0830 1661 3") is False

def test_bad_tax_id():
    assert len(norm_tax("12345678")) != 9

def test_bad_mobile():
    assert not norm_mobile("0223456789").startswith("+20")

def test_required_fields_reported():
    _, reasons, _ = validate_supplier({})
    assert "MISSING_FIELD:legal_name" in reasons
    assert "TAX_ID_INVALID" in reasons
