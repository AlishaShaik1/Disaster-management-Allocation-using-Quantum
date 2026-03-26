import re
import os

def repair():
    dataset_path = r"C:\Users\Alisha\Desktop\disater_management_quantum\backend\dataset\earthquake_alert_balanced_dataset.csv"
    fixed_path = r"C:\Users\Alisha\Desktop\disater_management_quantum\backend\dataset\earthquake_alert_balanced_dataset_fixed.csv"
    
    if not os.path.exists(dataset_path):
        print(f"Error: {dataset_path} not found")
        return

    with open(dataset_path, 'r') as f:
        content = f.read()

    # Fix header and concatenated rows
    # The labels are 'green', 'yellow', 'orange', 'red'
    # The header ends with 'alert'
    
    # 1. Insert newline after 'alert' if it's followed by a digit (start of first row)
    content = re.sub(r'(alert)(?=\d)', r'\1\n', content)
    
    # 2. Insert newline after each label if it's followed by a digit (start of next row)
    content = re.sub(r'(green|yellow|orange|red)(?=\d)', r'\1\n', content)
    
    with open(fixed_path, 'w') as f:
        f.write(content)
    
    print(f"Successfully wrote fixed dataset to {fixed_path}")
    # Print first few chars to verify
    print("Verification (first 100 chars):")
    print(content[:100])

if __name__ == "__main__":
    repair()
