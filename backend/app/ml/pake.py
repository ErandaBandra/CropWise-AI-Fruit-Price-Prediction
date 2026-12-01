import pandas as pd

df = pd.read_csv(
    "HARTI_CropWise_Price_Weather_Final.csv",
    nrows=5
)

print(df.columns.tolist())
print(df.head())