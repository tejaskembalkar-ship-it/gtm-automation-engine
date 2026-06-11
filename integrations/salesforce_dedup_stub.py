from __future__ import annotations

from typing import Dict, Iterable, List


def dedupe_against_salesforce(records: Iterable[Dict[str, str]]) -> List[Dict[str, str]]:
    """
    Placeholder for Phase 2 Salesforce-backed deduplication.

    Input is expected to be scout stage output records. The concrete
    implementation will query Salesforce and remove leads/accounts already
    present in CRM to prevent duplicate pipeline creation.
    """
    raise NotImplementedError(
        "Phase 2: Implement Salesforce dedup by querying existing Account/Lead/Contact "
        "records before Prometheus writer/rep stages execute."
    )
