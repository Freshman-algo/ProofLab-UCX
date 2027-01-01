# Copyright (c) 2026-2027 Uchenna Lesedi Manyaka (Uche Labs).
"""Sandbox payment ledger for ProofLab payments-safety practice. No real money."""

CHARGES = {}


def reset_state():
    CHARGES.clear()


def charge(order_id, amount_cents, idempotency_key):
    if not order_id or not idempotency_key:
        raise ValueError("order_id and idempotency_key are required")
    if not isinstance(amount_cents, int) or amount_cents <= 0:
        raise ValueError("amount_cents must be a positive integer")
    existing = CHARGES.get(idempotency_key)
    if existing:
        if existing["order_id"] != order_id or existing["amount_cents"] != amount_cents:
            raise ValueError("idempotency key reused with a different charge")
        return existing
    record = {
        "order_id": order_id,
        "amount_cents": amount_cents,
        "idempotency_key": idempotency_key,
        "status": "captured",
    }
    CHARGES[idempotency_key] = record
    return record
