#!/usr/bin/env bash

# Convenience shell functions for generating directories and running the GI_SR QE workflow.

run_them_3 () { 
    # Minimal setup pass: generate the directory, copy inputs, and write the first relax input.
    cur=$(pwd)
    x=$1
    y=$2
    N=2
    x1=$(echo "print(1-$x)" | python3)
    y1=$(echo "print(1-$y)" | python3)
    name=In${x}Ga${x1}As${y1}Sb${y}_cube_${N}x${N}x${N}
    mkdir dir_${name}
    cd dir_${name}
    #first_process.py -x $x -y $y -N $N $N $N --yamlbase ../cube_2.yaml --base ${name}
    cp ../ksection*.txt .
    cp ../*.json .
    write_Uin.py -x $x -y $y -N $N $N $N --base ${name}

    quantum_espresso_first_step.py -x $x -y $y -N $N $N $N \
     --yamlresult ${name}.result.yaml  \
     --crysresult ${name}.crys --nbnd 56 \
     --base ${name} --ksection ../ksection_relax.txt

    #srun -n ${SLURM_NPROCS} pw.x -i ${name}.relax.in > ${name}.relax.out

    #relax_crys.py -x $x -y $y -N $N $N $N --relaxout ${name}.relax.out --crysout ${name}.out.crys

	#quantum_espresso_scf.py -x $x -y $y -N $N $N $N --crysout ${name}.out.crys --nbnd 56 --ksection ../ksection_scf.txt --base ${name}
	
    #srun -n ${SLURM_NPROCS} pw.x -i ${name}.scf.in > ${name}.scf.out

	#remove_wfc.sh

    cd ${cur}
 }
 
 run_them () { 
     # Full workflow for enumerated .crys structures: relax, extract, SCF, then clean scratch files.
    cur=$(pwd)
    x=$1
    y=$2
    N=$3
    sl=$4
    ol=$5
    x1=$(echo "print(1-$x)" | python3)
    y1=$(echo "print(1-$y)" | python3)
    name=In${x}Ga${x1}As${y1}Sb${y}_cube_${N}x${N}x${N}
    #mkdir dir_${name}
    cd dir_${name}
    cur1=$(pwd)

    write_Uin.py -x $x -y $y -N $N $N $N --base ${name} --Ubase ../U_base.json

    make_crys.py -ba ${name} -bc ../base.cube_2x2x2.crys -sl $sl -ol $ol

    for file in ${name}.*.crys; do
        i=$(echo "$file" | sed -n 's/.*_cube_2x2x2\.\([0-9]*\)\.crys/\1/p')
        mkdir -p "calc_$i"
        mv ${name}.${i}.crys calc_$i/
    done

    echo $i

    for j in $(seq 0 $i) ; do
        cd calc_$j
        quantum_espresso_first_step.py -x $x -y $y -N $N $N $N \
         --yamlresult ${name}.result.yaml  \
         --crysresult ${name}.crys --nbnd 56 \
         --base ${name}.${j} --ksection ../../ksection_relax.txt \
         --U_file ../${name}.U_in.json --crysresult ${name}.${j}.crys\
         --input_data ../../input_data.json --pseudopotentials ../../pseudopotentials.json --lattice_constant_file ../../a_base.json

        srun -n ${SLURM_NPROCS} pw.x -i ${name}.${j}.relax.in > ${name}.${j}.relax.out 

        relax_crys.py -x $x -y $y -N $N $N $N --relaxout ${name}.$j.relax.out --crysout ${name}.$j.out.crys

        quantum_espresso_scf.py -x $x -y $y -N $N $N $N --crysout ${name}.${j}.out.crys \
                                --nbnd 56 --ksection ../../ksection_scf.txt --base ${name}.$j \
                                --input_data ../../input_data.json --pseudopotentials ../../pseudopotentials.json \
                                --U_file ../${name}.U_in.json 

        srun -n ${SLURM_NPROCS} pw.x -i ${name}.${j}.scf.in > ${name}.${j}.scf.out

        remove_wfc.sh

        cd $cur1
    done

    cd ${cur}
 }

run_them_2 () { 
    # Variant of run_them kept as a separate entry point for alternate invocation patterns.
    cur=$(pwd)
    x=$1
    y=$2
    N=$3
    sl=$4
    ol=$5
    x1=$(echo "print(1-$x)" | python3)
    y1=$(echo "print(1-$y)" | python3)
    name=In${x}Ga${x1}As${y1}Sb${y}_cube_${N}x${N}x${N}
    #mkdir dir_${name}
    cd dir_${name}
    cur1=$(pwd)

    write_Uin.py -x $x -y $y -N $N $N $N --base ${name} --Ubase ../U_base.json

    make_crys.py -ba ${name} -bc ../base.cube_2x2x2.crys -sl ${sl} -ol ${ol}

    for file in ${name}.*.crys; do
        i=$(echo "$file" | sed -n 's/.*_cube_2x2x2\.\([0-9]*\)\.crys/\1/p')
        mkdir -p "calc_$i"
        mv ${name}.${i}.crys calc_$i/
    done

    echo $i

    for j in $(seq 0 $i) ; do
        cd calc_$j
        quantum_espresso_first_step.py -x $x -y $y -N $N $N $N \
         --yamlresult ${name}.result.yaml  \
         --crysresult ${name}.crys --nbnd 56 \
         --base ${name}.${j} --ksection ../../ksection_relax.txt \
         --U_file ../${name}.U_in.json --crysresult ${name}.${j}.crys\
         --input_data ../../input_data.json --pseudopotentials ../../pseudopotentials.json --lattice_constant_file ../../a_base.json

        srun -n ${SLURM_NPROCS} pw.x -i ${name}.${j}.relax.in > ${name}.${j}.relax.out 

        relax_crys.py -x $x -y $y -N $N $N $N --relaxout ${name}.$j.relax.out --crysout ${name}.$j.out.crys

        quantum_espresso_scf.py -x $x -y $y -N $N $N $N --crysout ${name}.${j}.out.crys \
                                --nbnd 56 --ksection ../../ksection_scf.txt --base ${name}.$j \
                                --input_data ../../input_data.json --pseudopotentials ../../pseudopotentials.json \
                                --U_file ../${name}.U_in.json 

        srun -n ${SLURM_NPROCS} pw.x -i ${name}.${j}.scf.in > ${name}.${j}.scf.out

        remove_wfc.sh

        cd $cur1
    done

    cd ${cur}
 }

run_them_cont () { 
    # Resume an interrupted set of calculations, skipping directories with a finished SCF output.
    cur=$(pwd)
    x=$1
    y=$2
    N=$3
    x1=$(echo "print(1-$x)" | python3)
    y1=$(echo "print(1-$y)" | python3)
    name=In${x}Ga${x1}As${y1}Sb${y}_cube_${N}x${N}x${N}
    #mkdir dir_${name}
    cd dir_${name}
    cur1=$(pwd)

    for j in $(seq 0 9); do
        cd calc_$j
        ls
        # Check if any *.scf.out file contains 'DONE'
        scf_done=false
        for f in *.scf.out; do
            [[ -e "$f" ]] || continue  # skip if no .scf.out files exist
            if grep -q "DONE" "$f"; then
                scf_done=true
                break
            fi
        done

        if [[ "$scf_done" == false ]]; then
            echo "going $j"
            quantum_espresso_first_step.py -x $x -y $y -N $N $N $N \
            --yamlresult ${name}.result.yaml  \
            --crysresult ${name}.crys --nbnd 56 \
            --base ${name}.${j} --ksection ../../ksection_relax.txt \
            --U_file ../${name}.U_in.json --crysresult ${name}.${j}.crys \
            --input_data ../../input_data.json --pseudopotentials ../../pseudopotentials.json --lattice_constant_file ../../a_base.json

            srun -n ${SLURM_NPROCS} pw.x -i ${name}.${j}.relax.in > ${name}.${j}.relax.out 

            relax_crys.py -x $x -y $y -N $N $N $N --relaxout ${name}.$j.relax.out --crysout ${name}.$j.out.crys

            quantum_espresso_scf.py -x $x -y $y -N $N $N $N --crysout ${name}.${j}.out.crys \
                                    --nbnd 56 --ksection ../../ksection_scf.txt --base ${name}.$j \
                                    --input_data ../../input_data.json --pseudopotentials ../../pseudopotentials.json \
                                    --U_file ../${name}.U_in.json 

            srun -n ${SLURM_NPROCS} pw.x -i ${name}.${j}.scf.in > ${name}.${j}.scf.out

            remove_wfc.sh
        else
            echo "Skipping calc_$j: SCF already completed."
        fi

        cd "$cur1"
    done

    cd ${cur}
 }

run_them_cont_2 () { 
    # Resume variant that uses the alternate relaxation k-point section file.
    cur=$(pwd)
    x=$1
    y=$2
    N=$3
    x1=$(echo "print(1-$x)" | python3)
    y1=$(echo "print(1-$y)" | python3)
    name=In${x}Ga${x1}As${y1}Sb${y}_cube_${N}x${N}x${N}
    #mkdir dir_${name}
    cd dir_${name}
    cur1=$(pwd)

    for j in $(seq 0 9); do
        cd calc_$j
        ls
        # Check if any *.scf.out file contains 'DONE'
        scf_done=false
        for f in *.scf.out; do
            [[ -e "$f" ]] || continue  # skip if no .scf.out files exist
            if grep -q "DONE" "$f"; then
                scf_done=true
                break
            fi
        done

        for f in *.scf.out; do
            [[ -e "$f" ]] || continue  # skip if no .scf.out files exist
            if grep -q "DONE" "$f"; then
                scf_done=true
                break
            fi
        done

        if [[ "$scf_done" == false ]]; then
            echo "going $j"
            quantum_espresso_first_step.py -x $x -y $y -N $N $N $N \
            --yamlresult ${name}.result.yaml  \
            --crysresult ${name}.crys --nbnd 56 \
            --base ${name}.${j} --ksection ../../ksection_relax_2.txt \
            --U_file ../${name}.U_in.json --crysresult ${name}.${j}.crys \
            --input_data ../../input_data.json --pseudopotentials ../../pseudopotentials.json --lattice_constant_file ../../a_base.json

            srun -n ${SLURM_NPROCS} pw.x -i ${name}.${j}.relax.in > ${name}.${j}.relax.out 

            relax_crys.py -x $x -y $y -N $N $N $N --relaxout ${name}.$j.relax.out --crysout ${name}.$j.out.crys

            quantum_espresso_scf.py -x $x -y $y -N $N $N $N --crysout ${name}.${j}.out.crys \
                                    --nbnd 56 --ksection ../../ksection_scf.txt --base ${name}.$j \
                                    --input_data ../../input_data.json --pseudopotentials ../../pseudopotentials.json \
                                    --U_file ../${name}.U_in.json 

            srun -n ${SLURM_NPROCS} pw.x -i ${name}.${j}.scf.in > ${name}.${j}.scf.out

            remove_wfc.sh
        else
            echo "Skipping calc_$j: SCF already completed."
        fi

        cd "$cur1"
    done

    cd ${cur}
 }


run_them_meff () { 
    echo "here"
    cur=$(pwd)
    x=$1
    y=$2
    N=$3
    x1=$(echo "print(1-$x)" | python3)
    y1=$(echo "print(1-$y)" | python3)
    name=In${x}Ga${x1}As${y1}Sb${y}_cube_${N}x${N}x${N}
    #mkdir dir_${name}
    cd dir_${name}
    cur1=$(pwd)

    i=9
    for j in $(seq 0 $i) ; do
        cd calc_$j
        srun -n ${SLURM_NPROCS} pw.x -i ${name}.${j}.meff.in > ${name}.${j}.meff.out
        remove_wfc.sh

        cd $cur1
    done

    cd ${cur}
 }