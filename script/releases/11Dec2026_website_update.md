# Website update for the 11Dec2026 release

Notes for updating DEST-bio.github.io after the 11Dec2026 data release. This folder (`script/`) is excluded from the Jekyll build, so nothing here is published.

## What changed in the release

- Five Crimean samples renamed from `RU_` to `UA_` (sample ID, `locality`, directory and file names):

  | Old | New |
  |:--|:--|
  | RU_Cri_Yal_1_2014-06-20 | UA_Cri_Yal_1_2014-06-20 |
  | RU_Cri_Yal_1_2014-08-27 | UA_Cri_Yal_1_2014-08-27 |
  | RU_Cri_Yal_1_2015-06-24 | UA_Cri_Yal_1_2015-06-24 |
  | RU_Cri_Yal_1_2015-08-24 | UA_Cri_Yal_1_2015-08-24 |
  | RU_Cri_Yal_1_2016-08-20 | UA_Cri_Yal_1_2016-08-20 |

- BAM read groups rewritten with the new IDs, so **the BAM MD5s change**. The sync and bed files were only renamed, so their MD5s should not change; the script recomputes them anyway.
- New VCF/GDS files with the sample columns renamed:
  - `dest.mel.all.PoolSNP.001.50.11Dec2026.ann.vcf.gz` (+ `.tbi`, `.gds`)
  - `dest.mel.PoolSeq.SNAPE.001.50.11Dec2026.norep.eff.strict.vcf.gz` (+ `.tbi`, `.gds`). This file was newly added to the site. `INFO/ANN` was dropped (snpEff `EFF` is kept) to fit under Zenodo's 50 GB limit, which is why `.ann` is gone from its name. Its GDS has no `annotation/info/ANN`.
- *D. melanogaster* file names now start `dest.mel.` (24Aug2024 and earlier were plain `dest.`). `update_snp_tables.py` ignores the `mel.` when matching new files to old rows, so the 24Aug2024 rows still lose their "current version" tag.
- New metadata: `dest_v2.samps_11Dec2026.csv` (and `.xa.csv`, which adds the `sr` column).
- Added to the site for the first time:
  - *D. simulans* SNAPE (Dsim3.1 coordinates):
    - `dest.sim.all.SNAPE.001.50.20Nov2025.norep.eff.vcf.gz` (+ `.tbi`)
    - `dest.sim.all.SNAPE.001.50.20Nov2025.norep.eff.gds`

    These came from `/project/berglandlab/alan/privatePolymorphisms/simulans/` as `dest.sim.all.SNAPE.001.50.20Nov2025_sim.norep.NOREP.ann.eff.*`. In `DEST/vcf/` the VCF was renamed (`_sim` and `.NOREP.ann` dropped) and re-indexed, and its GDS was rebuilt by `tidyVCFs.sh` (see below). `AxisOfEndemism/zenodo/stage_zenodo.sh` stages the same data for Zenodo; check it uses the new names. It keeps its own version date (20Nov2025); the page's "current version" line follows the *D. melanogaster* files.
  - *D. simulans* metadata: `DEST-bio/DESTv2-SNAPE/analysis/simulans/metadata/simulans_pooled.meta.use.csv` (already on GitHub).

The cluster-side scripts that made these files are in `misc/1000G/renameDEST_RU_UA/` (`1.renameDirectories.sh`, `2.renameBAM.sh`, `3.renameVCF.sh`, `4.renameMetaData.sh`).

## Before touching the site

1. Scripts 1–3 have finished on Rivanna (directories renamed, BAMs reheadered, VCFs and GDS written).
2. **Know where the site serves files from.** `https://berglandlab.pods.uvarc.io/vcf/<file>` is served from `/project/berglandlab/DEST/vcf/`, and `…/gds/<file>` from `/project/berglandlab/DEST/gds/`. Script 3 writes the *D. melanogaster* VCFs to `DEST/vcf/`.
3. **Done (11 Dec 2026): all nine release files are in the served directories.** The *D. simulans* VCF was copied into `DEST/vcf/` and renamed. `script/releases/tidyVCFs.sh` (`sbatch --array=1-3`) then:
   - indexed the *D. simulans* VCF;
   - built the three GDS files with `vcf2gds.R`;
   - moved them into `DEST/gds/`;
   - cleared the old releases out of `DEST/vcf/`.

   To confirm:
   ```bash
   ls -lh /project/berglandlab/DEST/gds/*11Dec2026* /project/berglandlab/DEST/gds/dest.sim.* \
          /project/berglandlab/DEST/vcf/*11Dec2026* /project/berglandlab/DEST/vcf/dest.sim.*
   ```
4. **The new metadata is pushed to GitHub.** `dest_v2.samps_11Dec2026.csv` and `dest_v2.samps_11Dec2026.xa.csv` are written (not committed) in the local DESTv2 checkout under `populationInfo/`. The metadata page already links to `DEST-bio/DESTv2/main/populationInfo/dest_v2.samps_11Dec2026.csv`, so that link 404s until DESTv2 is committed and pushed.

## Steps

All commands run from the root of the DEST-bio.github.io repo. Steps 1 and 2 need the data files, so run them on Rivanna. Steps 3 and 4 can run anywhere the repo is checked out.

**1. Hash the release VCF/GDS files**
```bash
python3 script/update_snp_tables.py md5 \
    /project/berglandlab/DEST/gds/dest.mel.all.PoolSNP.001.50.11Dec2026.ann.gds \
    /project/berglandlab/DEST/vcf/dest.mel.all.PoolSNP.001.50.11Dec2026.ann.vcf.gz \
    /project/berglandlab/DEST/vcf/dest.mel.all.PoolSNP.001.50.11Dec2026.ann.vcf.gz.tbi \
    /project/berglandlab/DEST/gds/dest.mel.PoolSeq.SNAPE.001.50.11Dec2026.norep.eff.strict.gds \
    /project/berglandlab/DEST/vcf/dest.mel.PoolSeq.SNAPE.001.50.11Dec2026.norep.eff.strict.vcf.gz \
    /project/berglandlab/DEST/vcf/dest.mel.PoolSeq.SNAPE.001.50.11Dec2026.norep.eff.strict.vcf.gz.tbi \
    /project/berglandlab/DEST/gds/dest.sim.all.SNAPE.001.50.20Nov2025.norep.eff.gds \
    /project/berglandlab/DEST/vcf/dest.sim.all.SNAPE.001.50.20Nov2025.norep.eff.vcf.gz \
    /project/berglandlab/DEST/vcf/dest.sim.all.SNAPE.001.50.20Nov2025.norep.eff.vcf.gz.tbi \
    > script/releases/11Dec2026.md5.tsv
```

**2. Hash the renamed samples' files**
```bash
python3 script/update_snp_tables.py md5 \
    /project/berglandlab/DEST/dest_mapped/DESTv1/UA_Cri_Yal_*/*{.bed.gz,.masked.sync.gz,.masked.sync.gz.tbi,.mel.bam} \
    > script/releases/11Dec2026.samples.md5.tsv
```
Both steps read every byte (roughly 100 GB for step 1), so use an interactive job (`ijob`) or `sbatch` rather than the login node.

**3. SNP Tables page** (`docs/data-files/SNP-tables.md`, `assets/gds.txt`, `assets/vcf.txt`)
```bash
python3 script/update_snp_tables.py update script/releases/11Dec2026.md5.tsv --dry-run   # review the diff
python3 script/update_snp_tables.py update script/releases/11Dec2026.md5.tsv
python3 script/update_snp_tables.py update script/releases/11Dec2026.md5.tsv --check-urls  # once files are being served
```
- "The current version is …" becomes 11Dec2026.
- The 24Aug2024 GDS row loses "current version" and is relabelled `DEST_V2 - 24Aug2024`. (The 24Aug2024 VCF and `.tbi` rows were deleted by hand on 11 Dec 2026: those files are no longer in `DEST/vcf/`.)
- New rows, with MD5 and size, go at the top of the gds and vcf tables: *D. melanogaster* PoolSNP, then *D. melanogaster* SNAPE, then *D. simulans* SNAPE. New-row wording comes from `describe()` in the script.
- `assets/gds.txt` and `assets/vcf.txt` are rebuilt from the tables. Before this they were stale and missing the 24Aug2024 files.

**4. SYNC/BAM/BED and pipeline-output pages** (`_includes/*.html`, `assets/`, `samps.csv`)
```bash
python3 script/update_snp_tables.py rename ~/misc/1000G/renameDEST_RU_UA/sampleKey.csv \
    --md5 script/releases/11Dec2026.samples.md5.tsv --dry-run   # review the diff
python3 script/update_snp_tables.py rename ~/misc/1000G/renameDEST_RU_UA/sampleKey.csv \
    --md5 script/releases/11Dec2026.samples.md5.tsv
```
- Swaps old→new IDs in every text file under `_includes/`, `assets/` and `docs/`, and in `samps.csv`. The tables shown on `syncbambed.md` and `pipeline-output.md` are the `_includes/*.html` files.
- Sets the new MD5 for each renamed file wherever its hash appears: table rows, `url,md5` CSVs in `assets/util/MD5/`, and the alternating url/md5 `.txt` lists.
- Warns if a renamed file shows an MD5 on the site but isn't in the manifest. **Don't commit while any `.mel.bam` is in that warning**: its old MD5 is wrong now.
- A test on a copy of the repo touched 18 files: 325 ID replacements, and only the lines that mention these samples changed. Windows (CRLF) line endings in some assets are kept.

Both `update` and `rename` are safe to rerun; a second run changes nothing.

## Page edits already made by hand (11 Dec 2026)

- **Metadata page** (`docs/data-files/metadata.md`):
  - the *D. melanogaster* button now points to `dest_v2.samps_11Dec2026.csv` (current);
  - 24Aug2024 is kept as "Previous version";
  - a *D. simulans* section links to the DESTv2-SNAPE metadata.
- **Release notes** (`docs/CHANGE_LOG.md`), 11 December 2026 entry:
  - the *D. melanogaster* SNAPE file, including the dropped `ANN`;
  - the *D. simulans* SNAPE file and metadata;
  - the changed BAM MD5s;
  - the "meatadata" typo fixed.
- **SNP Tables page** (`docs/data-files/SNP-tables.md`): removed rows whose files are no longer served: the `dest.all.PoolSNP.001.50.24Aug2024.ann.vcf.gz` and `.vcf.gz.tbi` rows, and all nine DEST_V1 (10Nov2020) GDS, VCF and `.tbi` rows. The DEST_V1 header BCF rows stay. `assets/gds.txt` and `assets/vcf.txt` follow. Reran `update` to relabel the 24Aug2024 GDS row, which the Rivanna run had missed.
- **Release notes** (`docs/CHANGE_LOG.md`): corrected the *D. melanogaster* SNAPE and *D. simulans* file names, and noted the removed downloads.
- **Data Files overview** (`docs/data-files/1data-files.md`): the SNP Tables and Metadata rows now mention both species.

## Notes

- **Row order:** renamed rows stay where the `RU_` rows were; they aren't moved into alphabetical `UA_` order.

## Checks before committing

```bash
grep -rIl RU_Cri_Yal _includes assets docs samps.csv     # should print nothing
git diff --stat                                           # expect SNP-tables.md, assets/{gds,vcf}.txt, the per-sample tables and lists
bundle exec jekyll serve                                  # optional: check the pages render
```
Commit the two `.md5.tsv` manifests in `script/releases/` as well, as a record of where the hashes came from.
