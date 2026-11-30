#!/usr/bin/env python
# coding: utf-8

# In[1]:


import pandas as pd
import numpy as np
import re
import json
import sqlite3
import matplotlib.pyplot as plt


# In[2]:


import os 


# In[3]:


os.listdir(r"C:\Users\princ\OneDrive\Desktop\data")


# In[4]:


conn = sqlite3.connect(r"C:\Users\princ\OneDrive\Desktop\data\enterprise_database.db")


# In[5]:


cursor = conn.cursor()


# In[6]:


cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
print(cursor.fetchall())


# In[7]:


import pandas as pd

df = pd.read_sql_query("SELECT * FROM users", conn)
df.head(1000)


# In[8]:


rates_df = pd.read_csv(r"C:\Users\princ\OneDrive\Desktop\data\daily_exchange_rates.csv")


# In[9]:


rates_df


# In[10]:


file = open(r"C:\Users\princ\OneDrive\Desktop\data\server_logs.txt", "r")
content = file.read()
print(content)
file.close()


# In[11]:


with open(r"C:\Users\princ\OneDrive\Desktop\data\server_logs.txt", "r", encoding="utf-8") as file:
    log_lines = file.readlines()

print(log_lines[:5])


# In[12]:


transactions = []

for line in log_lines:

    if "eur_val" not in line:
        continue

    date = re.search(r"\[(.*?)\]", line).group(1)
    user = re.search(r'U-\d+', line).group()

    product = re.search(r'PRD-\d+', line).group()

    amount = float(re.search(r'eur_val"":([0-9.]+)', line).group(1))

    transactions.append([date, user, product, amount])

print("Total Transactions:", len(transactions))


# In[13]:


logs_df = pd.DataFrame(
    transactions,
    columns=["Date", "User_ID", "Product_ID", "EUR_Amount"]
)

logs_df.head()


# In[14]:


logs_df.info()


# In[15]:


logs_df.shape


# In[16]:


rates_df = pd.read_csv(r"C:\Users\princ\OneDrive\Desktop\data\daily_exchange_rates.csv")


# In[17]:


rates_df 


# In[18]:


logs_df["Date"] = pd.to_datetime(logs_df["Date"])

rates_df["Date"] = pd.to_datetime(rates_df["Date"])


# In[19]:


logs_df.dtypes


# In[20]:


rates_df.dtypes


# In[21]:


rates_df = rates_df.sort_values("Date")

rates_df["EUR_to_USD"] = rates_df["EUR_to_USD"].ffill()

rates_df.head()


# In[22]:


merged_df = pd.merge(
    logs_df,
    rates_df,
    on="Date",
    how="left"
)

merged_df["EUR_to_USD"] = merged_df["EUR_to_USD"].ffill()

merged_df.head()


# In[23]:


conn = sqlite3.connect(r"C:\Users\princ\OneDrive\Desktop\data\enterprise_database.db")


# In[24]:


query = "SELECT name FROM sqlite_master WHERE type='table';"

pd.read_sql(query, conn)


# In[25]:


query = "PRAGMA table_info(users);"

pd.read_sql(query, conn)


# In[26]:


users_df = pd.read_sql("SELECT * FROM users LIMIT 5;", conn)

users_df


# In[27]:


query = """
SELECT user_id, name, status, updated_at
FROM (
    SELECT *,
           ROW_NUMBER() OVER (
               PARTITION BY user_id
               ORDER BY updated_at DESC
           ) AS rn
    FROM users
)
WHERE rn = 1;
"""

latest_users_df = pd.read_sql(query, conn)

latest_users_df.head()


# In[28]:


latest_users_df.shape


# In[29]:


final_df = pd.merge(
    merged_df,
    latest_users_df,
    left_on="User_ID",
    right_on="user_id",
    how="left"
)

final_df.head()


# In[30]:


final_df["USD_Amount"] = final_df["EUR_Amount"] * final_df["EUR_to_USD"]

final_df[["EUR_Amount", "EUR_to_USD", "USD_Amount"]].head()


# In[31]:


top_customers = (
    final_df.groupby("User_ID")["USD_Amount"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

print(top_customers)


# In[32]:


top_products = (
    final_df.groupby("Product_ID")["USD_Amount"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

print(top_products)


# In[33]:


final_df["Month"] = final_df["Date"].dt.to_period("M")

monthly_sales = (
    final_df.groupby("Month")["USD_Amount"]
    .sum()
)

print(monthly_sales)


# In[34]:


import matplotlib.pyplot as plt

monthly_sales.plot(figsize=(10,5), marker="o")

plt.title("Monthly Revenue")
plt.xlabel("Month")
plt.ylabel("Revenue (USD)")
plt.grid(True)

plt.show()


# In[ ]:




