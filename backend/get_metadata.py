import pandas as pd
import os

def get_stats(filename):
    path = os.path.join("dataset", filename)
    if not os.path.exists(path):
        return f"File {filename} not found."
    df = pd.read_csv(path)
    res = [f"--- {filename} ---", f"Shape: {df.shape}", f"Columns: {df.columns.tolist()}"]
    if 'Flood?' in df.columns:
        res.append(f"Flood? values: {df['Flood?'].unique().tolist()}")
    if 'alert' in df.columns:
        res.append(f"alert values: {df['alert'].unique().tolist()}")
    if 'tsunami' in df.columns:
        res.append(f"tsunami values: {df['tsunami'].unique().tolist()}")
    res.append("Sample data:")
    res.append(df.head(3).to_string())
    res.append("Correlation with target if numeric:")
    # Filter for numeric columns
    numeric_df = df.select_dtypes(include=['number'])
    if not numeric_df.empty:
        # If target is also numeric or can be mapped
        pass
    return "\n".join(res)

with open("metadata.txt", "w") as f:
    f.write(get_stats("FloodPrediction.csv"))
    f.write("\n\n")
    f.write(get_stats("earthquake_alert_balanced_dataset.csv"))
    f.write("\n\n")
    f.write(get_stats("earthquake_data_tsunami.csv"))
