import re
import os

p = r"C:\Users\Alisha\Desktop\disater_management_quantum\backend\dataset\earthquake_alert_balanced_dataset.csv"
out = r"C:\Users\Alisha\Desktop\disater_management_quantum\backend\dataset\earthquake_alert_balanced_dataset_fixed.csv"

with open(p, 'r') as f:
    c = f.read()

# Fix header
c = re.sub(r'(alert)(?=\d)', r'\1\n', c)
# Fix rows
c = re.sub(r'(green|yellow|orange|red)(?=\d)', r'\1\n', c)

with open(out, 'w') as f:
    f.write(c)

print(f"Fixed file created: {out}")
