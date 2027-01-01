# Checkout safety example

This is a sandbox ledger, not a payment processor. It never talks to a card network and never spends money.

## Run the checks

```sh
python3 -m unittest discover -s examples/checkout-app -p 'test_*.py' -v
```

The tests show the production rule: a retry with the same idempotency key must not create a second charge.

## ProofLab path

If `scope.payments` is true, the evidence record needs a passed `payments_safety` gate. This fixture can support that gate for the retry case only. It does not prove a live checkout is safe.
