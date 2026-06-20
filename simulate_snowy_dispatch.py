import pandas as pd
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix
import os

print("当前工作目录:", os.getcwd())
print("开始模拟 Snowy 价格驱动调度...")

# =========================
# 1. 读取主表
# =========================
df = pd.read_csv("master_table_28days.csv")
df["SETTLEMENTDATE"] = pd.to_datetime(df["SETTLEMENTDATE"])
df = df.sort_values("SETTLEMENTDATE").reset_index(drop=True)

print("master_table_28days.csv 列名:", list(df.columns))
print("总行数:", len(df))

required_cols = ["SETTLEMENTDATE", "RRP", "grid_EI", "X1"]
for col in required_cols:
    if col not in df.columns:
        raise ValueError(f"缺少必要列: {col}")

# =========================
# 2. 自动识别时间间隔
# =========================
time_diff = df["SETTLEMENTDATE"].diff().dropna()
if len(time_diff) == 0:
    raise ValueError("数据行数太少，无法识别时间间隔")

dt_hours = time_diff.mode()[0].total_seconds() / 3600
print("识别到时间间隔（小时）:", dt_hours)

# =========================
# 3. 设置储能参数
# =========================
# 这些参数你后面可以改成别的情景
Pmax_MW = 2000.0         # 最大充/放电功率
duration_hours = 8.0     # 储能时长情景：8小时
Emax_MWh = Pmax_MW * duration_hours

eta_rt = 0.76            # 往返效率
eta_ch = np.sqrt(eta_rt)
eta_dis = np.sqrt(eta_rt)

soc_init = 0.5 * Emax_MWh   # 初始SOC设为50%
n = len(df)

print("Pmax_MW =", Pmax_MW)
print("duration_hours =", duration_hours)
print("Emax_MWh =", Emax_MWh)
print("eta_rt =", eta_rt)
print("初始SOC =", soc_init)

# =========================
# 4. 构造优化问题
# 变量顺序：
# [charge_0 ... charge_n-1,
#  discharge_0 ... discharge_n-1,
#  soc_0 ... soc_n]
# =========================
price = df["RRP"].to_numpy(dtype=float)

def idx_charge(t):
    return t

def idx_discharge(t):
    return n + t

def idx_soc(t):
    return 2 * n + t   # t = 0 ... n

n_vars = 2 * n + (n + 1)

# =========================
# 5. 目标函数：最大化套利收益
# max Σ(price * discharge * dt - price * charge * dt)
# linprog默认求最小值，所以改写成：
# min Σ(price * charge * dt - price * discharge * dt)
# =========================
c_obj = np.zeros(n_vars)
c_obj[:n] = price * dt_hours
c_obj[n:2*n] = -price * dt_hours

# =========================
# 6. 等式约束
# 6.1 soc_0 = soc_init
# 6.2 soc_(t+1) = soc_t + eta_ch*charge_t*dt - discharge_t*dt/eta_dis
# 6.3 soc_n = soc_init
# =========================
A_eq = lil_matrix((n + 2, n_vars))
b_eq = np.zeros(n + 2)

# 初始 SOC
A_eq[0, idx_soc(0)] = 1
b_eq[0] = soc_init

# SOC 递推
for t in range(n):
    A_eq[t + 1, idx_soc(t + 1)] = 1
    A_eq[t + 1, idx_soc(t)] = -1
    A_eq[t + 1, idx_charge(t)] = -eta_ch * dt_hours
    A_eq[t + 1, idx_discharge(t)] = dt_hours / eta_dis
    b_eq[t + 1] = 0

# 最终 SOC 回到初始值
A_eq[n + 1, idx_soc(n)] = 1
b_eq[n + 1] = soc_init

# =========================
# 7. 变量边界
# =========================
bounds = []

# charge bounds
for _ in range(n):
    bounds.append((0, Pmax_MW))

# discharge bounds
for _ in range(n):
    bounds.append((0, Pmax_MW))

# soc bounds
for _ in range(n + 1):
    bounds.append((0, Emax_MWh))

# =========================
# 8. 求解优化
# =========================
print("开始求解优化问题...")

result = linprog(
    c=c_obj,
    A_eq=A_eq.tocsr(),
    b_eq=b_eq,
    bounds=bounds,
    method="highs"
)

if not result.success:
    raise RuntimeError("优化失败: " + result.message)

print("优化成功")

x = result.x

# =========================
# 9. 提取结果
# =========================
charge_MW = x[:n]
discharge_MW = x[n:2*n]
soc = x[2*n:]

charge_MWh = charge_MW * dt_hours
discharge_MWh = discharge_MW * dt_hours

df["charge_MW"] = charge_MW
df["discharge_MW"] = discharge_MW
df["charge_MWh"] = charge_MWh
df["discharge_MWh"] = discharge_MWh
df["SOC_MWh"] = soc[:-1]
df["SOC_next_MWh"] = soc[1:]

# =========================
# 10. 标记运行状态
# =========================
df["operation"] = "idle"
df.loc[df["charge_MWh"] > 1e-6, "operation"] = "charge"
df.loc[df["discharge_MWh"] > 1e-6, "operation"] = "discharge"

# 如果既充又放，标记一下（理论上有可能，但一般极少）
df.loc[
    (df["charge_MWh"] > 1e-6) & (df["discharge_MWh"] > 1e-6),
    "operation"
] = "both"

# =========================
# 11. 计算每个时段的排放影响
# emissions_from_pumping = EI * charge_MWh
# avoided_emissions_from_generating = EI * discharge_MWh
# Y_interval = avoided - caused
# =========================
df["emissions_from_pumping_tCO2"] = df["grid_EI"] * df["charge_MWh"]
df["avoided_emissions_from_generating_tCO2"] = df["grid_EI"] * df["discharge_MWh"]

df["Y_interval_tCO2"] = (
    df["avoided_emissions_from_generating_tCO2"]
    - df["emissions_from_pumping_tCO2"]
)

# =========================
# 12. 整体结果
# =========================
total_charge = df["charge_MWh"].sum()
total_discharge = df["discharge_MWh"].sum()
total_y = df["Y_interval_tCO2"].sum()

if total_discharge > 0:
    y_norm = total_y / total_discharge
else:
    y_norm = np.nan

arbitrage_revenue = (
    (df["RRP"] * df["discharge_MWh"]).sum()
    - (df["RRP"] * df["charge_MWh"]).sum()
)

print("总充电量 MWh:", total_charge)
print("总放电量 MWh:", total_discharge)
print("总净减排 Y (tCO2):", total_y)
print("单位输出净减排 Y_norm (tCO2/MWh):", y_norm)
print("总套利收益:", arbitrage_revenue)

# =========================
# 13. 保存主结果文件
# =========================
df.to_csv("snowy_dispatch_28days.csv", index=False)

# =========================
# 14. 保存摘要文本
# =========================
with open("snowy_dispatch_summary.txt", "w", encoding="utf-8") as f:
    f.write("=== Snowy dispatch summary ===\n")
    f.write(f"Time interval (hours): {dt_hours}\n")
    f.write(f"Pmax_MW: {Pmax_MW}\n")
    f.write(f"duration_hours: {duration_hours}\n")
    f.write(f"Emax_MWh: {Emax_MWh}\n")
    f.write(f"round_trip_efficiency: {eta_rt}\n")
    f.write(f"Initial SOC (MWh): {soc_init}\n")
    f.write(f"Total charge (MWh): {total_charge}\n")
    f.write(f"Total discharge (MWh): {total_discharge}\n")
    f.write(f"Total Y (tCO2): {total_y}\n")
    f.write(f"Y_norm (tCO2/MWh): {y_norm}\n")
    f.write(f"Arbitrage revenue: {arbitrage_revenue}\n")

print("✅ snowy_dispatch_28days.csv 已生成")
print("✅ snowy_dispatch_summary.txt 已生成")
print(df.head())
print(df.tail())
