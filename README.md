# bio-kernel genomic reference structure

The top directory is split into:

- `taxons/` — generic source for taxon identifiers (NCBI taxonomy)
  - `taxons.json` — config: URLs, paths, and index locations for the taxon dump
  - `taxons.tsv` — local cache of NCBI scientific names, keyed by taxon ID

- `remotes/` — genomic and gene annotation references, organized by provider
  - each remote contains a signed `remote.json` + `.sig`
  - under each remote: `taxons/{taxon_id}/coordinate-assemblies/{system}/{build}/`
  - coordinate systems (e.g. `GRCh38`) contain sequence builds (e.g. `GRCh38.p14`, `hg38`)
  - annotations (e.g. genes/Gencode/v49) live under the specific sequence build they target
  - lifted annotations carry `"lifted": true` and full provenance in their `.json`


# some legacy code

https://ftp.ncbi.nlm.nih.gov/genomes/genbank/vertebrate_mammalian/Homo_sapiens/assembly_summary_historical.txt


gpg --detach-sign 9606.json
gpg --verify signatures/9606.json.sig 9606.json

