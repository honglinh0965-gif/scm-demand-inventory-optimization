# -*- coding: utf-8 -*-
"""
Created on Thu Dec 24 12:58:05 2026

@author: DELL
"""

import pandas as pd

df = pd.read_csv(r"D:\github\scm-demand-inventory-optimization\data\raw\DataCoSupplyChainDataset.csv", encoding="latin1")
df["order date (DateOrders)"] = pd.to_datetime(df["order date (DateOrders)"])

print("So dong du lieu:", len(df))
print("Khoang thoi gian:", df["order date (DateOrders)"].min(), "->", df["order date (DateOrders)"].max())
print("So don hang duy nhat (Order Id):", df["Order Id"].nunique())
print("So SKU duy nhat (Product Card Id):", df["Product Card Id"].nunique())
print("So nganh hang (Category Name):", df["Category Name"].nunique())