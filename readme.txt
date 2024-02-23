https://ftp.ncbi.nlm.nih.gov/genomes/genbank/vertebrate_mammalian/Homo_sapiens/assembly_summary_historical.txt


gpg --detach-sign 9606.json
gpg --verify signatures/9606.json.sig 9606.json

