import os
import pandas as pd

# =======================================================
# 1. EXTRAÇAO       
# =======================================================
df = pd.read_csv("data/sales.csv")
print(df.head())
print(df.shape)
print(df.dtypes)

# =======================================================
# 2. TRANSFORMAÇAO  
# =======================================================
df['data'] = pd.to_datetime(df['data'], errors='coerce')
df['mes'] = df['data'].dt.to_period('M').astype(str)
df['status'] = df['status'].str.strip().str.lower()
df = df.drop_duplicates()

df['receita'] = df['quantidade'] * df['preco_unitario']

# =======================================================
# 3. CARREGAMENTO   
# =======================================================
#Cria a pasta de saida caso ela não exista
os.makedirs("data_processed", exist_ok=True)
df.to_csv("data_processed/sales_clean.csv", index=False, decimal=',', sep=';')