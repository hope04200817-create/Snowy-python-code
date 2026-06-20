import pandas as pd

# 1. 读取数据
df = pd.read_csv("grid_emission_28days.csv")

# 2. 时间格式处理
df["SETTLEMENTDATE"] = pd.to_datetime(df["SETTLEMENTDATE"])

# 3. 按时间排序
df = df.sort_values("SETTLEMENTDATE").reset_index(drop=True)

# 4. 当前时段作为发电时段
df["EI_gen"] = df["grid_EI"]

# 5. 设置不同时间间隔
lags = {
    "1h": 12,
    "4h": 48,
    "8h": 96
}

# 6. 循环计算
for label, lag in lags.items():
    df[f"EI_pump_{label}"] = df["grid_EI"].shift(lag)
    df[f"y_{label}"] = df["EI_gen"] - df[f"EI_pump_{label}"]
    df[f"reduce_potential_{label}"] = df[f"y_{label}"] > 0

# 7. 查看每个情景的平均差值和减排潜力占比
for label in lags.keys():
    temp = df.dropna(subset=[f"EI_pump_{label}"])
    mean_y = temp[f"y_{label}"].mean()
    ratio = (temp[f"y_{label}"] > 0).mean()
    print(f"{label} 平均差值: {mean_y}")
    print(f"{label} 减排潜力占比: {ratio}")

# 8. 保存结果
df.to_csv("emission_difference_multi_lags.csv", index=False)
