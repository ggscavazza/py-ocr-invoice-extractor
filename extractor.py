import re
from dataclasses import dataclass, asdict
from decimal import Decimal
from typing import Optional


@dataclass(frozen=True)
class ExtractedReceipt:
    vendor: str
    date_iso: Optional[str]
    currency: str
    total: Decimal
    tax_id: Optional[str]

    def to_dict(self) -> dict:
        data = asdict(self)
        data["total"] = str(self.total)
        return data


AMOUNT_RE = re.compile(r"(?:TOTAL|AMOUNT DUE)[:\s]*([R$€£$]{1,2}|BRL|EUR|GBP|USD)?\s*([0-9]+(?:[.,][0-9]{2}))", re.IGNORECASE)
DATE_RE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")
TAX_ID_RE = re.compile(r"\b(?:NIF|CNPJ|TAX\s*ID)[:\s]*([0-9./-]{8,18})\b", re.IGNORECASE)


def normalize_currency(raw: Optional[str]) -> str:
    if not raw:
        return "EUR"
    mapping = {"R$": "BRL", "€": "EUR", "£": "GBP", "$": "USD"}
    return mapping.get(raw.strip(), raw.strip().upper())


def extract_receipt(text: str) -> ExtractedReceipt:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if not lines:
        raise ValueError("Receipt text cannot be empty.")

    amount_match = AMOUNT_RE.search(text)
    if not amount_match:
        raise ValueError("Could not locate total amount in receipt text.")

    currency = normalize_currency(amount_match.group(1))
    raw_total = amount_match.group(2).replace(",", ".")
    total = Decimal(raw_total)
    date_match = DATE_RE.search(text)
    tax_match = TAX_ID_RE.search(text)

    return ExtractedReceipt(
        vendor=lines[0],
        date_iso=date_match.group(1) if date_match else None,
        currency=currency,
        total=total,
        tax_id=tax_match.group(1) if tax_match else None,
    )
