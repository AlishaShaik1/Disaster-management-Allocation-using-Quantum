import re
import os

def fix_dataset():
    path = r"C:\Users\Alisha\Desktop\disater_management_quantum\backend\dataset\earthquake_alert_balanced_dataset.csv"
    if not os.path.exists(path):
        return "File not found"
        
    with open(path, 'r') as f:
        content = f.read()
    
    # If no newlines detected in the first chunk of data, it's definitely corrupt
    if '\n' not in content[100:1000]:
        # Fix header
        content = re.sub(r'(alert)(?=\d)', r'\1\n', content)
        # Fix labels: greed, yellow, orange, red
        content = re.sub(r'(green|yellow|orange|red)(?=\d)', r'\1\n', content)
        
        with open(path, 'w') as f:
            f.write(content)
        return "Dataset Repaired Successfully"
    return "Dataset Already Healthy"

if __name__ == "__main__":
    print(fix_dataset())
