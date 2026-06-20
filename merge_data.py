import pandas as pd

# =========================
# Step 1 读取文件
# =========================
x1 = pd.read_csv("X1_renewable_penetration.csv")
x2 = pd.read_csv("grid_emission_28days.csv")
y = pd.read_csv("emission_difference_multi_lags.csv")

# =========================
# Step 2 查看真实列名
# =========================
print("X1 columns:", x1.columns.tolist())
print("X2 columns:", x2.columns.tolist())
print("Y columns:", y.columns.tolist())

# =========================
# Step 3 找到时间列名称
# 如果你的时间列叫 SETTLEMENTDATE，就不用改
# 如果不是，就把下面左边改成你的真实列名
# =========================
time_col_x1 = x1.columns[0]
time_col_x2 = x2.columns[0]
time_col_y  = y.columns[0]

# 统一改名
x1 = x1.rename(columns={time_col_x1: "time"})
x2 = x2.rename(columns={time_col_x2: "time"})
y  = y.rename(columns={time_col_y: "time"})

# =========================
# Step 4 只保留需要的列
# X2 用 grid_EI
# Y 分别用 y_1h 和 y_4h
# =========================
x1 = x1[["time", "X1"]]
x2 = x2[["time", "grid_EI"]]
y1 = y[["time", "y_1h"]]
y4 = y[["time", "y_4h"]]

# 重命名，方便回归
x2 = x2.rename(columns={"grid_EI": "X2"})
y1 = y1.rename(columns={"y_1h": "Y"})
y4 = y4.rename(columns={"y_4h": "Y"})

# =========================
# Step 5 转换时间格式
# =========================
x1["time"] = pd.to_datetime(x1["time"])
x2["time"] = pd.to_datetime(x2["time"])
y1["time"] = pd.to_datetime(y1["time"])
y4["time"] = pd.to_datetime(y4["time"])

# =========================
# Step 6 合并 1h 数据
# =========================
final_1h = x1.merge(x2, on="time", how="inner")
final_1h = final_1h.merge(y1, on="time", how="inner")
final_1h = final_1h.dropna()

# =========================
# Step 7 合并 4h 数据
# =========================
final_4h = x1.merge(x2, on="time", how="inner")
final_4h = final_4h.merge(y4, on="time", how="inner")
final_4h = final_4h.dropna()

# =========================
# Step 8 保存
# =========================
final_1h.to_csv("final_dataset_1h.csv", index=False)
final_4h.to_csv("final_dataset_4h.csv", index=False)

print("总表生成完成！")
print("final_dataset_1h.csv 行数：", len(final_1h))
print("final_dataset_4h.csv 行数：", len(final_4h))

print("\n1h 数据预览：")
print(final_1h.head())

print("\n4h 数据预览：")
print(final_4h.head())
