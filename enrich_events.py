#!/usr/bin/env python3
"""
Simple enrichment script that simulates the behaviour of a Splunk heavy
forwarder performing a lookup and ingest-time rewrite.  It reads a CSV
mapping of host names to camr_id and destination values, matches each
event's host against the mapping (supporting wildcards), enriches the
event with two new fields, and prepends those values to the original
message (simulating an ingest-time rewrite).  The enriched events are
written as JSON.

Usage:
    python3 enrich_events.py
"""

import json
import csv
import fnmatch
from pathlib import Path


def load_mapping(csv_path: Path) -> list:
    """Load the mapping CSV into a list of dictionaries."""
    mapping = []
    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            mapping.append(row)
    return mapping


def find_mapping(host: str, mapping: list) -> dict:
    """Return the first mapping row whose host pattern matches the given host.

    Patterns may include wildcards (*).  If no match is found, return None.
    """
    for row in mapping:
        pattern = row["host"].strip()
        # If pattern is '*', match all hosts
        if fnmatch.fnmatchcase(host, pattern):
            return row
    return None


def enrich_event(event: dict, mapping: list) -> dict:
    """Enrich a single event using the mapping.  Returns a new event dict."""
    host = event.get("host", "")
    row = find_mapping(host, mapping)
    camr_id = row.get("camr_id", "UNKNOWN") if row else "UNKNOWN"
    dest = row.get("destination", "oip") if row else "oip"

    # Copy the event to avoid mutating the input
    new_event = dict(event)
    new_event["camr_id"] = camr_id
    new_event["destination"] = dest

    # Prepend to the raw message (simulate INGEST_EVAL rewrite)
    msg = event.get("message", "")
    new_event["message"] = f"camr_id={camr_id} destination={dest} {msg}"
    return new_event


def main():
    base_dir = Path(__file__).resolve().parent
    mapping_file = base_dir / "lookups" / "camr_dest_mapping.csv"
    input_file = base_dir / "sample_events.json"
    output_file = base_dir / "output_events.json"

    mapping = load_mapping(mapping_file)
    with input_file.open(encoding="utf-8") as f:
        events = json.load(f)

    enriched_events = [enrich_event(evt, mapping) for evt in events]
    with output_file.open("w", encoding="utf-8") as f:
        json.dump(enriched_events, f, indent=2)

    print(f"Enriched {len(enriched_events)} events. Output written to {output_file}")


if __name__ == "__main__":
    main()