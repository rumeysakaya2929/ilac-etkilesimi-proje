import pandas as pd
import numpy as np
df=pd.read_csv('veri_seti.csv',skiprows=1)
print(df.shape)
print(df.head())
print(df.describe())
print(df.info())
print(df.isnull().sum())
df=df.drop_duplicates()
df=df.dropna()
print(df.shape)