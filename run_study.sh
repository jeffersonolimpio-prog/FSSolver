#!/bin/bash
# run_study.sh - coleta para estudo dirigido: 60s/run, dc escalado, LS unlimited
# Uso: ./run_study.sh [parte]  onde parte = 1 | 2 | all
EXECUTAVEL="./build/aac-fs"
SAIDA="resultados_study.csv"
N_SEEDS=15
LOG="log_study.txt"
CONFIG="--dv08 1 --dv09 0 --dv11 2"  # insertion + RRT (validado)

exec > >(tee -a "$LOG") 2>&1
( while true; do sleep 300; echo "[heartbeat $(date +%H:%M:%S)] rodando..."; done ) &
HB=$!
trap "kill $HB 2>/dev/null" EXIT

PARTE="${1:-all}"
echo "instancia,dv01,seed,dc,timefactor,tardiness" > "$SAIDA"

# 8 instancias cobrindo todas as escalas
if [ "$PARTE" = "1" ] || [ "$PARTE" = "all" ]; then
    INSTANCIAS="instances_fssolver/tai20_5_0.dat instances_fssolver/tai20_5_1.dat \
                instances_fssolver/tai20_10_0.dat instances_fssolver/tai20_10_1.dat"
else
    INSTANCIAS="instances_fssolver/tai50_10_0.dat instances_fssolver/tai100_10_0.dat \
                instances_fssolver/tai200_20_0.dat instances_fssolver/tai500_20_0.dat"
fi

for inst in $INSTANCIAS; do
    nome=$(basename "$inst")
    n=$(echo "$nome" | sed -E 's/tai([0-9]+)_([0-9]+)_.*/\1/')
    m=$(echo "$nome" | sed -E 's/tai([0-9]+)_([0-9]+)_.*/\2/')

    # dc escalado (validado nos testes): proporcional ao tamanho
    if [ "$n" -ge 500 ]; then DC=25
    elif [ "$n" -ge 200 ]; then DC=15
    elif [ "$n" -ge 100 ]; then DC=10
    elif [ "$n" -ge 50 ]; then DC=10
    else DC=8; fi

    # timefactor para dar ~60s: tf = 60000 / (n*m)
    TF=$(( 60000 / (n * m) ))
    [ "$TF" -lt 1 ] && TF=1

    echo "=== $(date +%H:%M:%S) $nome (n=$n m=$m) dc=$DC tf=$TF (~60s) ==="
    for dv in 0 3 4 7; do
        for s in $(seq 1 $N_SEEDS); do
            extra=""
            [ "$dv" = "7" ] && extra="--w 10"
            res=$($EXECUTAVEL --instance "$inst" --obj t --iga --dv01 $dv \
                  --seed $s --dc $DC --timefactor $TF $CONFIG $extra 2>/dev/null)
            echo "$nome,$dv,$s,$DC,$TF,$res" >> "$SAIDA"
            echo "  [$(date +%H:%M:%S)] $nome dv01=$dv seed=$s -> $res"
        done
        echo "  [$(date +%H:%M:%S)] dv01=$dv concluido"
    done
done
echo "[$(date +%H:%M:%S)] Pronto! Linhas: $(wc -l < $SAIDA)"