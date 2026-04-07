#!/usr/bin/env python3
import yaml
import os
import sys

def rename_cif_files(result_yaml_path):
    # Get base name (before .result.yaml)
    base = os.path.basename(result_yaml_path).replace(".result.yaml", "")

    # Load the YAML file and extract sorted cids
    with open(result_yaml_path, 'r') as f:
        data = yaml.safe_load(f)

    configurations = data.get("configurations", {})
    cids = sorted(configurations.keys(), key=int)

    # Rename files
    for i, cid in enumerate(cids):
        old_filename = f"{cid}.cif"
        new_filename = f"{base}.{i}.cif"
        if os.path.exists(old_filename):
            os.rename(old_filename, new_filename)
            print(f"Renamed: {old_filename} -> {new_filename}")
        else:
            print(f"Warning: {old_filename} not found. Skipping.")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python rename_cifs.py <yourfile.result.yaml>")
    else:
        rename_cif_files(sys.argv[1])