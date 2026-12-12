---
layout: default
title: Release Notes
nav_order: 6
permalink: /changelog
---
# Release Notes
---

### 11 December 2026
* Renamed Crimean samples to list UA as prefix (`RU_Cri_Yal_*` -> `UA_Cri_Yal_*`, 5 samples)
* Fixed metadata: `dest_v2.samps_11Dec2026.csv`
* Renamed BAM headers (read groups now carry the UA names, so the MD5 hashes of these BAMs have changed)
* Reheadered VCF and rebuilt GDS
* New VCF, GDS, and metadata files have 11Dec2026 string.
* Added the DEST_V2 *D. melanogaster* SNAPE SNP table to the [SNP Tables](/data-files/SNP-tables) page (VCF + GDS): `dest.mel.PoolSeq.SNAPE.001.50.11Dec2026.norep.eff.strict`. PoolSeq samples, no replicates. The snpEff `ANN` field was dropped to reduce file size; the snpEff `EFF` annotation is retained.
* Added the DEST *D. simulans* SNAPE SNP table (VCF + GDS, Dsim3.1 coordinates): `dest.sim.all.SNAPE.001.50.20Nov2025.norep.eff`
* Added the *D. simulans* sample metadata to the [Metadata](/data-files/metadata) page
* Removed the DEST_V1 (10Nov2020) VCF and GDS downloads and the 24Aug2024 VCF download from the SNP Tables page; the 24Aug2024 GDS and the DEST_V1 header BCFs are still available

### 24 August 2024
* Newest version is now 24August2024
* Several latitudes and longitudes were incorrect in previous verisons of the DESTv2 meta-data. This led to problems with the automatic identification of provinces and subsequent sample names. Lat & long entries have been manually corrected by the collectors and the sample metadata has been updated.
* sample metadata fixed: `DESTv2/populationInfo/scripts/update_sampleMetaData_26August2024.R`
* VCF/GDS fixed: `DESTv2/populationInfo/scripts/update_DataFiles_26August2024.sh`
* mapping output renamed: `DESTv2/populationInfo/scripts/update_pipelineOutputNames_24August2024.sh`

### 3 May 2024
* Update the metadata to include standardized baits and country codes
* Fix problematic sample name: "IT_Sas_Rec_1_2018-10-18" should be "PR_Sas_Rec_1_2018-10-18"
* sample metadata fixed: `DESTv2/populationInfo/scripts/update_sampleMetaData_3May2024.R`
* VCF/GDS fixed: `DESTv2/populationInfo/scripts/update_DataFiles_3May2024.sh`
