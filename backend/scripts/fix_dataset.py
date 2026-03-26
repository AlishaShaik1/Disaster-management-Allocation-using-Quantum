import re

path = r"C:\Users\Alisha\Desktop\disater_management_quantum\backend\dataset\earthquake_alert_balanced_dataset.csv"
with open(path, 'r') as f:
    content = f.read()

# Fix header
# It likely looks like 'magnitude,depth,cdi,mmi,sig,alert'
# But if it's all one line, we need to insert a newline after the first 'alert'
# And after every subsequent alert (green, yellow, orange, red)
# unless they are already at the end.

# Replace labels with label + newline
# Labels are green, yellow, orange, red
# Note: be careful not to replace parts of other words if any.
# In this dataset, they seem to be at the end of rows.

# First, let's replace the header's alert with alert\n
content = content.replace("magnitude,depth,cdi,mmi,sig,alert", "magnitude,depth,cdi,mmi,sig,alert\n")

# Now replace color labels with [color]\n
# We'll use regex to match the color followed by the next number
content = re.sub(r'(green|yellow|orange|red)(?=\d)', r'\1\n', content)

fixed_path = path.replace(".csv", "_fixed.csv")
with open(fixed_path, 'w') as f:
    f.write(content)

print(f"Fixed CSV saved to {fixed_path}")
