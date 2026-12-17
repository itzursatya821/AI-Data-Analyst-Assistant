import pandas as pd
import numpy as np
import os

np.random.seed(42)

os.makedirs("dataset", exist_ok=True)

products = ["Laptop", "Mobile", "Tablet", "Monitor", "Keyboard"]
cities = ["Bhopal", "Indore", "Delhi", "Mumbai", "Pune"]

data = {
    "Product": np.random.choice(products, 100),
    "Sales": np.random.randint(10000, 100000, 100),
    "Quantity": np.random.randint(1, 20, 100),
    "City": np.random.choice(cities, 100),
    "Discount": np.random.randint(0, 30, 100),
    "Profit": np.random.randint(1000, 20000, 100)
}

df = pd.DataFrame(data)

df.to_csv("dataset/sales.csv", index=False)

print("100 Records Dataset Created Successfully!")
print(df.head())
print("Total Records:", len(df))