import os
import sys

import yaml

if len(sys.argv) < 3:
    print("Usage: python update_config.py <config_path> <project_name>")
    sys.exit(1)

config_path = sys.argv[1]
project_name_val = sys.argv[2]
data = {}

try:
    if os.path.exists(config_path):
        with open(config_path) as f_in:
            loaded_data = yaml.safe_load(f_in)
            if isinstance(loaded_data, dict):
                data = loaded_data
            else:
                # File exists but is not a dictionary, overwrite with new structure
                print(
                    f"Warning: {
                        config_path
                    } existed but was not a valid dictionary. It will be overwritten."
                )
    # If file doesn't exist, data remains an empty dict, which is fine.
except yaml.YAMLError as e:
    print(
        f"Warning: Error parsing YAML from {config_path}: {
            e
        }. File will be overwritten."
    )
except Exception as e:
    print(f"Warning: Could not read {config_path}: {e}. File will be treated as new.")


data["project_name"] = project_name_val

try:
    with open(config_path, "w") as f_out:
        yaml.safe_dump(data, f_out, sort_keys=False)
    # print(f"Successfully updated {config_path} with project_name: {project_name_val}")
except Exception as e:
    print(f"Error: Could not write to {config_path}: {e}")
    sys.exit(1)
