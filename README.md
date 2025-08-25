# HF Test Environment

This directory contains a simple simulation of the heavy forwarder (HF) solution
described in the report. It demonstrates how to enrich log events with two
additional metadata fields (`camr_id` and `destination`) based on the host
name. The enrichment logic is driven by a CSV mapping file and a small Python
script.

## Directory structure

```
hf_test/
├── lookups/
│   └── camr_dest_mapping.csv  # mapping of host to camr_id and destination
├── props.conf                 # sample Splunk props configuration for reference
├── transforms.conf            # sample Splunk transforms configuration for reference
├── sample_events.json         # input events used by the demo script
├── enrich_events.py           # script that enriches events using the mapping
├── output_events.json         # output produced by the demo script
└── README.md                  # this file
```

## How it works

1. `lookups/camr_dest_mapping.csv` contains three columns: `host`, `camr_id`
   and `destination`. Each row defines the application identifier (`camr_id`)
   and destination (`vision` or `oip`) for a given host. In a real Splunk
   deployment this file would be maintained centrally on the heavy forwarder.

2. `props.conf` and `transforms.conf` show how Splunk would be configured to
   apply a lookup during event parsing. These files are provided for
   reference and are not used directly by the Python script.

3. `sample_events.json` is a list of input events. Each event has a `host`
   field and a `message` field representing the raw log line. In practice
   these events would come from universal forwarders.

4. `enrich_events.py` reads the mapping CSV and the input events, performs a
   lookup by host, and adds two new fields (`camr_id` and `destination`). It
   also prepends those values to the raw log message, simulating an
   ingest-time rewrite. The enriched events are written to `output_events.json`.

## Running the demo

Use the following command inside the container to run the enrichment script:

```bash
python3 enrich_events.py
```

This command reads `sample_events.json`, enriches the events, and writes
`output_events.json`. You can inspect the output file to see the augmented
events.