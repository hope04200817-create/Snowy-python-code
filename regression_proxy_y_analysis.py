import pandas as pd
import numpy as np
import statsmodels.api as sm

print("开始进行 proxy-based Y 回归分析...")

# 1. 读取数据
df = pd.read_csv("snowy_dispatch_proxy.csv")
df["SETTLEMENTDATE"] = pd.to_datetime(df["SETTLEMENTDATE"])

# 2. 因变量
Y = df["Y_interval_proxy_tCO2"]

# 3. 基础自变量
X_base = df[["X1", "RRP", "grid_EI"]]

# 4. 价格组 dummy，必须转成 0/1
price_dummies = pd.get_dummies(
    df["price_group"],
    prefix="price",
    drop_first=True,
    dtype=int
)

# 5. 合并自变量
X = pd.concat([X_base, price_dummies], axis=1)

# 6. 加常数项
X = sm.add_constant(X, has_constant="add")

# 7. 合并 Y 和 X
reg_df = pd.concat([Y.rename("Y"), X], axis=1)

# 8. 强制全部转成数字
reg_df = reg_df.apply(pd.to_numeric, errors="coerce")

# 9. 删除缺失值
reg_df = reg_df.replace([np.inf, -np.inf], np.nan).dropna()

# 10. 重新分离 Y 和 X
Y_clean = reg_df["Y"].astype(float)
X_clean = reg_df.drop(columns=["Y"]).astype(float)

# 11. 检查数据类型
print("回归数据类型：")
print(X_clean.dtypes)

# 12. 回归
model = sm.OLS(Y_clean, X_clean).fit()

# 13. 输出和保存
print(model.summary())

with open("regression_results_proxy_y.txt", "w", encoding="utf-8") as f:
    f.write(model.summary().as_text())

print("✅ regression_results_proxy_y.txt 已生成")
