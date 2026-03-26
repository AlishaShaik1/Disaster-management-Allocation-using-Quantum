import os
import sys

# Add backend to path
sys.path.append(os.getcwd())

from scripts.train_predictor import train_flood_model, train_earthquake_model, train_tsunami_model

print("Starting Individual Training...")

try:
    print("\n--- Training Flood ---")
    train_flood_model()
    print("Flood Done.")
except Exception as e:
    print(f"Flood Failed: {e}")

try:
    print("\n--- Training Earthquake ---")
    train_earthquake_model()
    print("Earthquake Done.")
except Exception as e:
    print(f"Earthquake Failed: {e}")

try:
    print("\n--- Training Tsunami ---")
    train_tsunami_model()
    print("Tsunami Done.")
except Exception as e:
    print(f"Tsunami Failed: {e}")

print("\nIndividual Training Execution Finished.")
