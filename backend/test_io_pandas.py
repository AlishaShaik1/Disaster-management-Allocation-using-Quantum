import os
import pandas as pd

log_file = 'io_test.txt'
with open(log_file, 'w') as f:
    f.write('Starting test...\n')

try:
    csv_path = 'dataset/FloodPrediction.csv'
    if os.path.exists(csv_path):
        with open(log_file, 'a') as f:
            f.write(f'Found {csv_path}\n')
        df = pd.read_csv(csv_path)
        with open(log_file, 'a') as f:
            f.write(f'Read CSV successfully. Shape: {df.shape}\n')
    else:
        with open(log_file, 'a') as f:
            f.write(f'{csv_path} NOT FOUND\n')
except Exception as e:
    with open(log_file, 'a') as f:
        f.write(f'Error: {e}\n')

with open(log_file, 'a') as f:
    f.write('Test finished.\n')
