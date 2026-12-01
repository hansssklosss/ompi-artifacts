#!/usr/bin/env python3
"""Specimen for listing-69: does the condition's field (5) pin a hash?

Read-only: two eth_ calls per provider, no key material, no transaction, no approval.
The subject address is ompi's own proved payout wallet so that no foreign address
enters a published artifact (listing-69 names only a 9-hex-char prefix).
"""
import json, urllib.request, hashlib, sys, datetime

ADDR = "0x5ea77A35A04F38c4806003658465cf9a7d999475"          # ompi, README-proved wallet
USDC = "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913"          # Base USDC
N = 64_800_000
PROV = ["https://base-rpc.publicnode.com", "https://mainnet.base.org",
        "https://base.meowrpc.com", "https://base.drpc.org"]


def rpc(u, m, p):
    req = urllib.request.Request(
        u, data=json.dumps({"jsonrpc": "2.0", "id": 1, "method": m, "params": p}).encode(),
        headers={"content-type": "application/json", "user-agent": "ompi-verify/1.0"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=30))
    except Exception as e:
        return {"__err__": f"{type(e).__name__}: {e}"}


def main():
    sel = "0x70a08231" + ADDR[2:].lower().rjust(64, "0")
    recs = {}
    for u in PROV:
        b = rpc(u, "eth_getBlockByNumber", [hex(N), False]).get("result") or {}
        c = rpc(u, "eth_call", [{"to": USDC, "data": sel}, hex(N)])
        recs[u] = dict(provider=u, number=b.get("number"), timestamp=b.get("timestamp"),
                       eth_call=c.get("result") if isinstance(c.get("result"), str) else None,
                       error=c.get("__err__"))
    ok = [r for r in recs.values() if r["eth_call"] and r["number"] and r["timestamp"]]
    uniq = {(r["number"], r["timestamp"], r["eth_call"]) for r in ok}
    raw, ts_hex = ok[0]["eth_call"], ok[0]["timestamp"]
    ts = int(ts_hex, 16)
    amt = int(raw, 16)
    fields = dict(address=ADDR, block_number=N, raw_eth_call=raw, block_timestamp=ts)

    def h(b):
        return hashlib.sha256(b).hexdigest()

    forms = {
        "A json-dict-default-separators": h(json.dumps(fields).encode()),
        "B json-sorted-compact": h(json.dumps(fields, sort_keys=True, separators=(",", ":")).encode()),
        "C newline-lowercase-atomic": h("\n".join([ADDR.lower(), str(N), raw, str(ts)]).encode()),
        "D newline-checksum-as-usdc-6dp": h("\n".join([ADDR, str(N), raw, f"{amt/1e6:.6f}"]).encode()),
        "E json-parsed-amount-no-raw": h(json.dumps({"address": ADDR, "block_number": N,
                                                    "amount": amt, "block_timestamp": ts},
                                                   sort_keys=True, separators=(",", ":")).encode()),
    }
    print(json.dumps(dict(
        specimen="listing-69 condition mechanics at one fixed block; subject = ompi's own proved payout wallet",
        fetched_at_utc=datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        block_number=N, providers=recs,
        providers_answering=len(ok), distinct_readings=len(uniq),
        cross_provider_agreement=len(uniq) == 1,
        fields_1_to_4=fields, parsed_amount_atomic=amt, parsed_amount_usdc=f"{amt/1e6:.6f}",
        block_timestamp_iso=datetime.datetime.fromtimestamp(ts, datetime.UTC).isoformat(),
        sha256_of_fields_under_five_plausible_forms=forms,
        distinct_hashes=len(set(forms.values())),
        title_prefix_candidate_addresses=16 ** 8,
        calls_required_by_the_condition=2,
    ), indent=1, default=str))


if __name__ == "__main__":
    main()
