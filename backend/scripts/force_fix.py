import re
import os

path = r"C:\Users\Alisha\Desktop\disater_management_quantum\backend\dataset\earthquake_alert_balanced_dataset.csv"
out_path = r"C:\Users\Alisha\Desktop\disater_management_quantum\backend\dataset\earthquake_fixed.csv"

with open(path, 'r', encoding='utf-8', errors='ignore') as f:
    content = f.read()

# remove all existing newlines first just in case
content = content.replace('\n', '').replace('\r', '')

content = re.sub(r'(alert)(?=\d)', r'\1\n', content)
content = re.sub(r'(green|yellow|orange|red)(?=\d)', r'\1\n', content)

with open(out_path, 'w', encoding='utf-8') as f:
    f.write(content)

print(f"Wrote {len(content)} bytes to {out_path}")
with open(r"C:\Users\Alisha\Desktop\disater_management_quantum\backend\done_fix.txt", 'w') as f:
    f.write("DONE")
