import traceback
import sys

def main():
    try:
        import re
        path = r"C:\Users\Alisha\Desktop\disater_management_quantum\backend\dataset\earthquake_alert_balanced_dataset.csv"
        out_path = r"C:\Users\Alisha\Desktop\disater_management_quantum\backend\dataset\earthquake_fixed.csv"
        
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
            
        content = content.replace("\n", "").replace("\r", "")
        content = re.sub(r'(alert)(?=\d)', r'\1\n', content)
        content = re.sub(r'(green|yellow|orange|red)(?=\d)', r'\1\n', content)
        
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(content)
            
        with open(r"C:\Users\Alisha\Desktop\disater_management_quantum\backend\result_gemini.txt", "w") as f:
            f.write(f"SUCCESS {len(content)} bytes\n")
    except Exception as e:
        with open(r"C:\Users\Alisha\Desktop\disater_management_quantum\backend\result_gemini.txt", "w") as f:
            f.write(traceback.format_exc())

if __name__ == "__main__":
    main()
