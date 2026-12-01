import pandas as pd

path = r"C:\Users\User\Downloads\Crop-Market-Intelligence (1)\Crop-Market-Intelligence\data\raw\HARTI_CropWise_Price_Weather_Final.csv"

df = pd.read_csv(path, nrows=0)

print("\nDATASET COLUMNS:")
for column in df.columns:
    print(column)