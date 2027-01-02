#!/bin/bash
cd /workspaces/FSSolver
# tf corretos para reproduzir os limites do estudo original:
#  20x5=60s(tf=600)  20x10=60s(tf=300)  50x10=30s(tf=60)
#  100x10=60s(tf=60) 200x20=120s(tf=30) 500x20=240s(tf=24)
CONFIGS=(
  "instances_fssolver/tai20_5_0.dat 20 5 600"
  "instances_fssolver/tai20_5_1.dat 20 5 600"
  "instances_fssolver/tai20_10_0.dat 20 10 300"
  "instances_fssolver/tai20_10_1.dat 20 10 300"
  "instances_fssolver/tai50_10_0.dat 50 10 60"
  "instances_fssolver/tai100_10_0.dat 100 10 60"
  "instances_fssolver/tai200_20_0.dat 200 20 30"
  "instances_fssolver/tai500_20_0.dat 500 20 24"
)
: > jobs_construct.txt
for cfg in "${CONFIGS[@]}"; do
  set -- $cfg
  inst=$1; nome=$(basename "$inst"); tf=$4
  for dv in 0 3 4 7; do
    for s in $(seq 1 15); do
      echo "$inst $nome $dv $s $tf" >> jobs_construct.txt
    done
  done
done
echo "Total jobs: $(wc -l < jobs_construct.txt)"
