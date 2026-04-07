# GI_SR Tools

This directory contains the small workflow scripts that support the `GI_SR` alloy-supercell calculations. The files here are mostly glue code around `sqsgenerator`, Quantum ESPRESSO, and a few local text formats such as `.yaml`, `.crys`, and `.xyz`.

## Workflow overview

The usual flow is:

1. Generate or enumerate alloy configurations.
2. Convert the chosen configuration into a `.crys` file.
3. Write interpolated `U` parameters for the composition.
4. Generate a QE relaxation input.
5. Extract the relaxed crystal structure from the QE output.
6. Generate the final QE SCF input.

The `run_them_functions.sh` helpers automate most of those steps when sourced into a shell.

## Main scripts

### Structure generation and conversion

- `first_process.py`: fills a YAML template for a requested composition, runs `sqsgen`, and writes `.crys` and `.xyz` outputs.
- `make_crys.py`: converts all configurations from a `.result.yaml` file into one or more `.crys` files by replacing placeholder sublattice labels.
- `yaml_class.py`: reusable class for loading sqsgenerator YAML files and exporting `.xyz` / `.crys` representations.
- `yaml_files.py`: older standalone conversion helpers that do similar YAML-to-structure exports without the class wrapper.
- `xyz_nn_maker.py`: relabels atoms by their nearest-neighbor environment, useful for environment-specific tagging.

### QE input generation

- `IGAS_supercell.py`: core helper that builds QE input files from YAML or `.crys` structures, injects custom k-point sections, and appends Hubbard `U` blocks.
- `quantum_espresso_first_step.py`: writes the initial relaxation input from either a YAML result or a `.crys` file.
- `quantum_espresso_scf.py`: writes the SCF input using the relaxed `.crys` structure and recovered lattice constant.
- `write_Uin.py`: interpolates the Hubbard `U` values for the requested alloy composition and writes a `*.U_in.json` file.
- `relax_crys.py`: parses QE relaxation output and writes the lowest-energy relaxed structure back to `.crys` format.

### Shell workflow helpers

- `run_them_functions.sh`: shell functions for setting up directories and running relax/SCF steps across many generated configurations.
- `remove_wfc.sh`: deletes large QE scratch files such as `wfc`, `hub`, and `mix` outputs.
- `setup_sqsgenerator.sh`: loads the module stack and Python environment needed for `sqsgen`.
- `setup_supercell.sh`: loads QE and the Python helper paths required by the GI_SR supercell scripts.

## Usage notes

- Most scripts assume they are run from inside a calculation directory containing files such as `input_data.json`, `pseudopotentials.json`, `U_base.json`, and the relevant `ksection*.txt` files.
- The shell setup files should be sourced rather than executed:

```bash
source /work/i254/i254/gentles/GI_SR/tools/setup_sqsgenerator.sh
source /work/i254/i254/gentles/GI_SR/tools/setup_supercell.sh
```

- The `run_them*` functions are also intended to be sourced first:

```bash
source /work/i254/i254/gentles/GI_SR/tools/run_them_functions.sh
run_them 1.0 0.5 3 A Ga
```

- Several scripts hard-code assumptions about local directory naming, Slurm variables such as `SLURM_NPROCS`, and the shared `/work/i254/i254/gentles` environment.

## Suggested maintenance direction

If this directory grows further, the clean split would be:

- keep reusable library code in importable Python modules,
- keep CLI entry points as small wrappers,
- move the long shell workflow functions into versioned job scripts or a simple Python driver.