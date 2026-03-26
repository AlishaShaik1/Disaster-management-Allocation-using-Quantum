import sys

def main():
    try:
        path = r"C:\Users\Alisha\Desktop\disater_management_quantum\backend\dataset\earthquake_alert_balanced_dataset.csv"
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
            
        content = content.replace("green", "green\n").replace("yellow", "yellow\n").replace("orange", "orange\n").replace("red", "red\n").replace("alert", "alert\n")
        
        # Remove empty newlines at end
        content = content.replace("\n\n", "\n")
        
        # Write back
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
            
        print(f"DONE PURE STRING REPLACE: {len(content)}")
    except Exception as e:
        print("ERROR:")
        print(e)
        
if __name__ == "__main__":
    main()
