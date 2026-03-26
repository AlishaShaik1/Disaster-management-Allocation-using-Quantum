import sys
import traceback
import os

# Ensure we are in the backend directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

with open("training_log.txt", "w") as f:
    f.write("Starting Generalized Training Diagnostic...\n")
    try:
        # Add scripts to path if necessary
        sys.path.append(os.getcwd())
        
        import scripts.train_predictor as tp
        f.write("Imported scripts.train_predictor successfully.\n")
        
        f.write("Calling tp.train_all()...\n")
        tp.train_all()
        f.write("tp.train_all() finished successfully.\n")
        
    except Exception as e:
        f.write(f"CRITICAL ERROR: {e}\n")
        f.write(traceback.format_exc())
        f.write("\n")
