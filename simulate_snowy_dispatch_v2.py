import pandas as pd
import numpy as np

print("开始计算升级版 Y...")

# =========================
# 1. 读取调度结果
# =========================
df = pd.read_csv("snowy_dispatch_28days.csv")
df["SETTLEMENTDATE"] = pd.to_datetime(df["SETTLEMENTDATE"])

# =========================
# 2. 构造 EI_charge（真实）
# =========================
df["EI_charge"] = df["grid_EI"]

# =========================
# 3. 构造 EI_discharge（关键升级）
# 方法：基于电价分位数
# =========================

q_low = df["RRP"].quantile(0.3)
q_high = df["RRP"].quantile(0.7)

print("低价阈值:", q_low)
print("高价阈值:", q_high)

# 默认用平均 EI
df["EI_discharge"] = df["grid_EI"]

# 高价时 → 假设替代低碳电源（气）
# 👉 简单做法：降低 EI（比如乘0.7）
df.loc[df["RRP"] >= q_high, "EI_discharge"] = df["grid_EI"] * 0.7

# 低价时 → 假设替代高碳（煤）
df.loc[df["RRP"] <= q_low, "EI_discharge"] = df["grid_EI"] * 1.1

# =========================
# 4. 计算升级版 Y
# =========================
df["Y_interval_v2"] = (
    df["EI_discharge"] * df["discharge_MWh"]
    - df["EI_charge"] * df["charge_MWh"]
)

# =========================
# 5. 汇总
# =========================
total_y_v2 = df["Y_interval_v2"].sum()

total_discharge = df["discharge_MWh"].sum()
if total_discharge > 0:
    y_norm_v2 = total_y_v2 / total_discharge
else:
    y_norm_v2 = np.nan

print("升级版 Total Y:", total_y_v2)
print("升级版 Y_norm:", y_norm_v2)

# =========================
# 6. 保存
# =========================
df.to_csv("snowy_dispatch_v2.csv", index=False)

with open("summary_v2.txt", "w") as f:
    f.write(f"Total Y v2: {total_y_v2}\n")
    f.write(f"Y_norm v2: {y_norm_v2}\n")

print("✅ snowy_dispatch_v2.csv 已生成")
