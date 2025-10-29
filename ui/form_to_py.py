import os
import re
import tempfile
import subprocess
from importlib import resources

def convert_ui_to_py(ui_file, output_file):
    # Check if the .ui file exists in the current directory
    if not os.path.exists(ui_file):
        print(f"Error: {ui_file} does not exist.")
        return
    
    try:
        # Convert .ui file to .py using pyside6-uic
        subprocess.run(['pyside6-uic', ui_file, '-o', output_file], check=True)

    except subprocess.CalledProcessError as e:
        print(f"Error converting .ui to .py: {e}")
    except FileNotFoundError:
        print("pyside6-uic command not found. Make sure PySide6 is installed.")

def fix_alignment_flag(file_path):
    # Check if the .py file exists before trying to modify it
    if not os.path.exists(file_path):
        print(f"Error: {file_path} does not exist.")
        return
    
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()

    # Use regex to replace occurrences of 'Qt.AlignmentFlag.Qt.AlignmentFlag' with 'Qt'
    fixed_content = re.sub(r'Qt\.AlignmentFlag\.Qt\.AlignmentFlag', 'Qt', content)

    # Save the updated content back to the .py file
    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(fixed_content)

# Extract resources and convert .ui to .py
with tempfile.TemporaryDirectory() as temp_dir:
    # Extract the .ui file to a temporary location
    ui_file_name = "form.ui"
    ui_file_path = os.path.join(temp_dir, ui_file_name)
    with resources.open_binary("dreammachine.ui.dreammachine", ui_file_name) as f:
        with open(ui_file_path, "wb") as temp_file:
            temp_file.write(f.read())

    # Define the output .py file path
    output_file_name = "app_ui.py"
    output_file_path = os.path.join(temp_dir, output_file_name)

    # Convert the .ui file to a .py file
    convert_ui_to_py(ui_file_path, output_file_path)

    # Fix alignment flags in the generated .py file
    fix_alignment_flag(output_file_path)