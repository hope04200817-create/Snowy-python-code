import pandas as pd
import numpy as np

print("开始结果分析...")

# =========================
# 1. 读取数据
# =========================
df = pd.read_csv("snowy_dispatch_v2.csv")
df["SETTLEMENTDATE"] = pd.to_datetime(df["SETTLEMENTDATE"])

print("数据行数:", len(df))

# =========================
# 2. 方向1：按 X1（可再生占比）分析
# =========================
print("\n=== 按可再生占比 X1 分组 ===")

df["X1_group"] = pd.qcut(df["X1"], 4, labels=["Low", "Mid-Low", "Mid-High", "High"])

x1_result = df.groupby("X1_group").agg({
    "Y_interval_v2": ["mean", "sum"],
    "discharge_MWh": "sum"
})

x1_result.columns = ["Y_mean", "Y_total", "total_discharge"]

# 计算单位排放
x1_result["Y_norm"] = x1_result["Y_total"] / x1_result["total_discharge"]

print(x1_result)

# 保存
x1_result.to_csv("analysis_X1.csv")


# =========================
# 3. 方向2：按电价分析
# =========================
print("\n=== 按电价 RRP 分组 ===")

df["price_group"] = pd.qcut(df["RRP"], 4, labels=["Low", "Mid-Low", "Mid-High", "High"])

price_result = df.groupby("price_group").agg({
    "Y_interval_v2": ["mean", "sum"],
    "discharge_MWh": "sum"
})

price_result.columns = ["Y_mean", "Y_total", "total_discharge"]
price_result["Y_norm"] = price_result["Y_total"] / price_result["total_discharge"]

print(price_result)

price_result.to_csv("analysis_price.csv")


# =========================
# 4. 方向3：回归分析
# =========================
print("\n=== 回归分析 ===")

import statsmodels.api as sm

# 变量
X = df[["X1", "RRP", "grid_EI"]]
Y = df["Y_interval_v2"]

# 加常数项
X = sm.add_constant(X)

model = sm.OLS(Y, X).fit()

print(model.summary())

# 保存回归结果
with open("regression_results_v2.txt", "w") as f:
    f.write(model.summary().as_text())


# =========================
# 5. 简单相关性（辅助理解）
# =========================
print("\n=== 相关性矩阵 ===")

corr = df[["Y_interval_v2", "X1", "RRP", "grid_EI"]].corr()
print(corr)

corr.to_csv("correlation_matrix.csv")

print("\n✅ 分析完成，已生成文件：")
print("analysis_X1.csv")
print("analysis_price.csv")
print("regression_results_v2.txt")
print("correlation_matrix.csv")
