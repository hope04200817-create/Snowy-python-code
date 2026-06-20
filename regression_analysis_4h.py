import pandas as pd
import statsmodels.api as sm

# =========================
# Step 1 读取数据
# =========================
df = pd.read_csv("final_dataset_4h.csv")

# =========================
# Step 2 查看数据（可选）
# =========================
print(df.head())
print(df.describe())

# =========================
# Step 3 定义变量
# =========================
X = df[["X1", "X2"]]
Y = df["Y"]

# 加常数项
X = sm.add_constant(X)

# =========================
# Step 4 回归
# =========================
model = sm.OLS(Y, X).fit()

# =========================
# Step 5 保存结果到 txt 文件
# =========================
with open("regression_results_4h.txt", "w") as f:
    f.write(model.summary().as_text())

print("回归结果已保存为 regression_results_4h.txt")
