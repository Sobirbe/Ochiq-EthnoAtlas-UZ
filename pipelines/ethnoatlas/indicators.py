"""Descriptive indicators (spec section 8). Pure functions, no causal claims."""
import math

def shares(counts):
    total = sum(counts)
    return [c / total for c in counts] if total else [0.0] * len(counts)

def fractionalization(counts):
    return 1.0 - sum(p * p for p in shares(counts))

def herfindahl(counts):
    return sum(p * p for p in shares(counts))

def shannon(counts):
    return -sum(p * math.log(p) for p in shares(counts) if p > 0)

def effective_number_shannon(counts):
    return math.exp(shannon(counts))

def effective_number_simpson(counts):
    h = herfindahl(counts)
    return 1.0 / h if h else 0.0

def location_quotient(group_in_region, region_total, group_national, national_total):
    if not region_total or not national_total or not group_national:
        return None
    return (group_in_region / region_total) / (group_national / national_total)

def pp_change(share2, share1):
    return 100.0 * (share2 - share1)
