import os

def fix_dataset():
    path = r"C:\Users\Alisha\Desktop\disater_management_quantum\backend\dataset\earthquake_alert_balanced_dataset.csv"
    if not os.path.exists(path):
        print("File not found")
        return
        
    with open(path, 'r') as f:
        content = f.read()
    
    # Let's forcefully replace all labels followed by digits with the label + newline
    # Labels are green, yellow, orange, red
    # Also the header 'alert'
    import re
    
    # Only if it seems corrupt (very few lines)
    if content.count('\n') < 100:
        print("Dataset is corrupt! Fixing...")
        content = re.sub(r'(alert)(?=\d)', r'\1\n', content)
        content = re.sub(r'(green|yellow|orange|red)(?=\d)', r'\1\n', content)
        
        with open(path, 'w') as f:
            f.write(content)
        print("Fixed dataset.")
    else:
        print("Dataset seems ok. Newlines:", content.count('\n'))

if __name__ == "__main__":
    fix_dataset()
