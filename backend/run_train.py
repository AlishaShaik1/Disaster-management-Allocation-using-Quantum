import sys
import traceback

try:
    import scripts.train_predictor as tp
    tp.train_all()
except Exception as e:
    with open("python_err.txt", "w") as f:
        f.write(traceback.format_exc())
        f.write("\n" + str(e))
