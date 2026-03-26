import pandas as pd
df = pd.read_csv(r"C:\Users\Alisha\Desktop\disater_management_quantum\backend\dataset\earthquake_data_tsunami.csv")
print("Tsunami class distribution:")
print(df['tsunami'].value_counts(normalize=True))
print("Total rows:", len(df))
