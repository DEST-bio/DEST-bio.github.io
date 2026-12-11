#!/usr/bin/env bash
#
#SBATCH -J tidyVCF # A single job name for the array
#SBATCH --cpus-per-task=10 # vcf2gds.R runs 10 workers
#SBATCH -N 1 # on one node
#SBATCH -t 0-48:00 # 48 hours
#SBATCH --mem 24G
#SBATCH -o /scratch/aob2x/compBio/logs/tidyVCF.%A_%a.out # Standard output
#SBATCH -e /scratch/aob2x/compBio/logs/tidyVCF.%A_%a.err # Standard error
#SBATCH -p standard
#SBATCH --account berglandlab_standard

### one array task per VCF (see VCFS below)
### run as:  sbatch --array=1-3 ~/DEST-bio.github.io/script/releases/tidyVCFs.sh
### sacct -j 24334086

#mv dest.sim.all.SNAPE.001.50.20Nov2025_sim.norep.NOREP.ann.eff.vcf.gz dest.sim.all.SNAPE.001.50.20Nov2025_sim.norep.eff.vcf.gz

set -euo pipefail

RSCRIPT=${RSCRIPT:-~/DESTv3/snpCalling/scatter_gather_annotate/vcf2gds.R}
SIM_VCF=dest.sim.all.SNAPE.001.50.20Nov2025_sim.norep.eff.vcf.gz

VCFS=(
  dest.mel.all.PoolSNP.001.50.11Dec2026.ann.vcf.gz
  dest.mel.PoolSeq.SNAPE.001.50.11Dec2026.norep.eff.strict.vcf.gz
  "$SIM_VCF"
)

TASK=${SLURM_ARRAY_TASK_ID:?set SLURM_ARRAY_TASK_ID (1-${#VCFS[@]})}
if (( TASK < 1 || TASK > ${#VCFS[@]} )); then
  echo "SLURM_ARRAY_TASK_ID=$TASK is outside 1-${#VCFS[@]}" >&2
  exit 1
fi
VCF=${VCFS[TASK-1]}

run() {
  echo "+ $*"
  [[ -n ${DRY_RUN:-} ]] || "$@"
}

echo "task $TASK: $VCF"

module load gcc/14.2.0 openmpi/5.0.7 R/4.6.0
cd /project/berglandlab/DEST/vcf

### only the simulans VCF needs indexing; do it in its own task, before vcf2gds.R reads it
if [[ $VCF == "$SIM_VCF" ]]; then
  module load htslib
  if [[ -s $VCF.tbi && $VCF.tbi -nt $VCF ]]; then
    echo "index $VCF.tbi already up to date"
  else
    run tabix -f -p vcf "$VCF"
  fi
fi

run Rscript --vanilla "$RSCRIPT" "$VCF"

mv dest.mel.all.PoolSNP.001.50.11Dec2026.ann.gds.gz                    ../gds/dest.mel.all.PoolSNP.001.50.11Dec2026.ann.gds
mv dest.mel.PoolSeq.SNAPE.001.50.11Dec2026.norep.eff.strict.gds.gz     ../gds/dest.mel.PoolSeq.SNAPE.001.50.11Dec2026.norep.eff.strict.gds
mv dest.sim.all.SNAPE.001.50.20Nov2025_sim.norep.eff.gds.gz            ../gds/dest.sim.all.SNAPE.001.50.20Nov2025_sim.norep.eff.gds


rm *10Nov2020* *25Feb2023* *26April2023* *3May2024* *8Jun2023*

mv dest.sim.all.SNAPE.001.50.20Nov2025_sim.norep.eff.gds dest.sim.all.SNAPE.001.50.20Nov2025.norep.eff.gds