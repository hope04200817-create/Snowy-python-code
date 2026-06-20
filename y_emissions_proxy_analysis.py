import pandas as pd
import numpy as np

print("开始计算 proxy-based Y...")

# =========================
# 1. 读取调度结果
# =========================
df = pd.read_csv("snowy_dispatch_28days.csv")
df["SETTLEMENTDATE"] = pd.to_datetime(df["SETTLEMENTDATE"])

# =========================
# 2. 基础清理
# =========================
required_cols = [
    "SETTLEMENTDATE", "RRP", "grid_EI",
    "charge_MWh", "discharge_MWh"
]
for col in required_cols:
    if col not in df.columns:
        raise ValueError(f"缺少必要列: {col}")

# 给很小的数做阈值处理，避免浮点误差
eps = 1e-6
df.loc[df["charge_MWh"].abs() < eps, "charge_MWh"] = 0
df.loc[df["discharge_MWh"].abs() < eps, "discharge_MWh"] = 0

# =========================
# 3. 标记运行状态
# =========================
df["operation"] = "idle"
df.loc[df["charge_MWh"] > 0, "operation"] = "charge"
df.loc[df["discharge_MWh"] > 0, "operation"] = "discharge"
df.loc[
    (df["charge_MWh"] > 0) & (df["discharge_MWh"] > 0),
    "operation"
] = "both"

# =========================
# 4. 用价格分位数构造 proxy 分组
# =========================
q_low = df["RRP"].quantile(0.3)
q_high = df["RRP"].quantile(0.7)

print("低价阈值:", q_low)
print("高价阈值:", q_high)

def classify_price(rrp):
    if rrp <= q_low:
        return "low_price"
    elif rrp >= q_high:
        return "high_price"
    else:
        return "mid_price"

df["price_group"] = df["RRP"].apply(classify_price)

# =========================
# 5. 先做“真实观察统计”
# 不修改 EI，只看不同组的真实 EI 分布
# =========================
group_summary = df.groupby("price_group").agg(
    intervals=("SETTLEMENTDATE", "count"),
    avg_RRP=("RRP", "mean"),
    avg_grid_EI=("grid_EI", "mean"),
    total_charge_MWh=("charge_MWh", "sum"),
    total_discharge_MWh=("discharge_MWh", "sum")
).reset_index()

# 分 operation + price_group 看更细的结构
operation_summary = df.groupby(["price_group", "operation"]).agg(
    intervals=("SETTLEMENTDATE", "count"),
    avg_RRP=("RRP", "mean"),
    avg_grid_EI=("grid_EI", "mean"),
    total_charge_MWh=("charge_MWh", "sum"),
    total_discharge_MWh=("discharge_MWh", "sum")
).reset_index()

# =========================
# 6. 构造 proxy EI
# 核心思路：
#   EI_charge：仍使用每个充电时段的真实 grid_EI
#   EI_discharge_proxy：不用人为乘系数，
#                       而是用不同价格组内“真实平均 EI”作为 proxy
# =========================

# 6.1 每个价格组的平均 EI（基于全部时段）
price_group_avg_ei = (
    df.groupby("price_group")["grid_EI"]
    .mean()
    .to_dict()
)

# 6.2 放电侧 proxy EI：按 price_group 映射
df["EI_discharge_proxy"] = df["price_group"].map(price_group_avg_ei)

# 6.3 充电侧 EI：仍然使用真实观察值
df["EI_charge_actual"] = df["grid_EI"]

# =========================
# 7. 计算两套 Y
# A. baseline：原始版本（真实 EI）
# B. proxy：放电侧使用 price-group proxy EI
# =========================

# A. baseline
df["emissions_from_pumping_baseline_tCO2"] = (
    df["grid_EI"] * df["charge_MWh"]
)

df["avoided_emissions_from_generating_baseline_tCO2"] = (
    df["grid_EI"] * df["discharge_MWh"]
)

df["Y_interval_baseline_tCO2"] = (
    df["avoided_emissions_from_generating_baseline_tCO2"]
    - df["emissions_from_pumping_baseline_tCO2"]
)

# B. proxy-based
df["emissions_from_pumping_proxy_tCO2"] = (
    df["EI_charge_actual"] * df["charge_MWh"]
)

df["avoided_emissions_from_generating_proxy_tCO2"] = (
    df["EI_discharge_proxy"] * df["discharge_MWh"]
)

df["Y_interval_proxy_tCO2"] = (
    df["avoided_emissions_from_generating_proxy_tCO2"]
    - df["emissions_from_pumping_proxy_tCO2"]
)

# =========================
# 8. 汇总整体结果
# =========================
total_charge = df["charge_MWh"].sum()
total_discharge = df["discharge_MWh"].sum()

total_y_baseline = df["Y_interval_baseline_tCO2"].sum()
total_y_proxy = df["Y_interval_proxy_tCO2"].sum()

if total_discharge > 0:
    y_norm_baseline = total_y_baseline / total_discharge
    y_norm_proxy = total_y_proxy / total_discharge
else:
    y_norm_baseline = np.nan
    y_norm_proxy = np.nan

# =========================
# 9. 分价格组汇总 Y
# =========================
y_by_group = df.groupby("price_group").agg(
    avg_RRP=("RRP", "mean"),
    avg_grid_EI=("grid_EI", "mean"),
    total_charge_MWh=("charge_MWh", "sum"),
    total_discharge_MWh=("discharge_MWh", "sum"),
    Y_baseline_tCO2=("Y_interval_baseline_tCO2", "sum"),
    Y_proxy_tCO2=("Y_interval_proxy_tCO2", "sum")
).reset_index()

# =========================
# 10. 保存结果
# =========================
df.to_csv("snowy_dispatch_proxy.csv", index=False)
group_summary.to_csv("price_group_summary.csv", index=False)
operation_summary.to_csv("price_operation_summary.csv", index=False)
y_by_group.to_csv("y_by_price_group.csv", index=False)

with open("summary_proxy.txt", "w", encoding="utf-8") as f:
    f.write("=== Proxy-based Y summary ===\n")
    f.write(f"Low price threshold (30th percentile): {q_low}\n")
    f.write(f"High price threshold (70th percentile): {q_high}\n")
    f.write("\n")
    f.write(f"Total charge (MWh): {total_charge}\n")
    f.write(f"Total discharge (MWh): {total_discharge}\n")
    f.write("\n")
    f.write(f"Baseline Total Y (tCO2): {total_y_baseline}\n")
    f.write(f"Baseline Y_norm (tCO2/MWh): {y_norm_baseline}\n")
    f.write("\n")
    f.write(f"Proxy Total Y (tCO2): {total_y_proxy}\n")
    f.write(f"Proxy Y_norm (tCO2/MWh): {y_norm_proxy}\n")
    f.write("\n")
    f.write("Average EI by price group:\n")
    for k, v in price_group_avg_ei.items():
        f.write(f"  {k}: {v}\n")

print("总充电量 MWh:", total_charge)
print("总放电量 MWh:", total_discharge)
print("Baseline Total Y:", total_y_baseline)
print("Baseline Y_norm:", y_norm_baseline)
print("Proxy Total Y:", total_y_proxy)
print("Proxy Y_norm:", y_norm_proxy)

print("各价格组平均 EI:")
for k, v in price_group_avg_ei.items():
    print(k, ":", v)

print("✅ snowy_dispatch_proxy.csv 已生成")
print("✅ price_group_summary.csv 已生成")
print("✅ price_operation_summary.csv 已生成")
print("✅ y_by_price_group.csv 已生成")
print("✅ summary_proxy.txt 已生成")
