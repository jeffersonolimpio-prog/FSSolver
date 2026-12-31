#!/bin/bash

EXECUTAVEL="./build/aac-fs"
SAIDA="resultados_tardiness.csv"
N_SEEDS=5
TIMEFACTOR=2
W_BEAM=10

echo "instancia,dv01,seed,tardiness" > "$SAIDA"

# 2 instancias de cada tamanho (12 instancias no total)
INSTANCIAS=$(ls instances/tai20_5_0.dat instances/tai20_5_1.dat \
                 instances/tai20_10_0.dat instances/tai20_10_1.dat \
                 instances/tai50_10_0.dat instances/tai50_10_1.dat \
                 instances/tai50_20_0.dat instances/tai50_20_1.dat \
                 instances/tai100_10_0.dat instances/tai100_10_1.dat \
                 instances/tai100_20_0.dat instances/tai100_20_1.dat 2>/dev/null)

TOTAL=$(echo "$INSTANCIAS" | wc -w)
echo "Rodando $TOTAL instancias x 8 dv01 x $N_SEEDS seeds..."
i=0

for inst in $INSTANCIAS; do
    i=$((i+1))
    nome=$(basename "$inst")
    echo "=== [$i/$TOTAL] $nome ==="
    for dv in 0 1 2 3 4 5 6 7; do
        for s in $(seq 1 $N_SEEDS); do
            extra=""
            if [ "$dv" = "7" ]; then extra="--w $W_BEAM"; fi
            res=$($EXECUTAVEL --instance "$inst" --obj t --iga --dv01 $dv --seed $s --timefactor $TIMEFACTOR $extra 2>/dev/null)
            echo "$nome,$dv,$s,$res" >> "$SAIDA"
        done
        echo "  dv01=$dv concluido"
    done
done

echo "Pronto! Resultados em $SAIDA"