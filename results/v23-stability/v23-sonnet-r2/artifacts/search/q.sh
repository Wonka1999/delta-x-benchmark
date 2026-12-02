#!/bin/bash
# usage: q.sh UNIPROT
curl -s -X POST https://search.rcsb.org/rcsbsearch/v2/query -H 'Content-Type: application/json' -d "{\"query\":{\"type\":\"terminal\",\"service\":\"text\",\"parameters\":{\"attribute\":\"rcsb_polymer_entity_container_identifiers.reference_sequence_identifiers.database_accession\",\"operator\":\"exact_match\",\"value\":\"$1\"}},\"return_type\":\"entry\",\"request_options\":{\"return_all_hits\":true}}"
