import pandas as pd
import os

print("当前工作目录:", os.getcwd())
print("开始构建 master table...")

# =========================
# 1. 读取三个文件
# =========================
price = pd.read_csv("price_28days.csv")
ei = pd.read_csv("grid_emission_28days.csv")
x1 = pd.read_csv("X1_renewable_penetration.csv")

print("price_28days.csv 列名:", list(price.columns))
print("grid_emission_28days.csv 列名:", list(ei.columns))
print("X1_renewable_penetration.csv 列名:", list(x1.columns))

# =========================
# 2. 统一时间格式
# =========================
price["SETTLEMENTDATE"] = pd.to_datetime(price["SETTLEMENTDATE"])
ei["SETTLEMENTDATE"] = pd.to_datetime(ei["SETTLEMENTDATE"])
x1["SETTLEMENTDATE"] = pd.to_datetime(x1["SETTLEMENTDATE"])

# =========================
# 3. 自动识别并统一列名
# =========================

# ---- price 文件 ----
if "RRP" not in price.columns:
    if "price" in price.columns:
        price = price.rename(columns={"price": "RRP"})
    elif "PRICE" in price.columns:
        price = price.rename(columns={"PRICE": "RRP"})
    else:
        raise ValueError("price_28days.csv 中没有找到价格列 RRP")

# ---- EI 文件 ----
if "grid_EI" not in ei.columns:
    ei_candidates = [c for c in ei.columns if "ei" in c.lower()]
    if len(ei_candidates) >= 1:
        ei = ei.rename(columns={ei_candidates[0]: "grid_EI"})
        print(f"已将 {ei_candidates[0]} 重命名为 grid_EI")
    else:
        raise ValueError("grid_emission_28days.csv 中没有找到 grid_EI 列")

# ---- X1 文件 ----
if "X1" not in x1.columns:
    x1_candidates = [c for c in x1.columns if "x1" in c.lower() or "renewable" in c.lower()]
    if len(x1_candidates) >= 1:
        x1 = x1.rename(columns={x1_candidates[0]: "X1"})
        print(f"已将 {x1_candidates[0]} 重命名为 X1")
    else:
        raise ValueError("X1_renewable_penetration.csv 中没有找到 X1 列")

# =========================
# 4. 只保留需要的列
# =========================
price = price[["SETTLEMENTDATE", "RRP"]].copy()
ei = ei[["SETTLEMENTDATE", "grid_EI"]].copy()
x1 = x1[["SETTLEMENTDATE", "X1"]].copy()

# =========================
# 5. 检查重复时间戳
# =========================
price_dup = price["SETTLEMENTDATE"].duplicated().sum()
ei_dup = ei["SETTLEMENTDATE"].duplicated().sum()
x1_dup = x1["SETTLEMENTDATE"].duplicated().sum()

print("price 重复时间戳数量:", price_dup)
print("ei 重复时间戳数量:", ei_dup)
print("x1 重复时间戳数量:", x1_dup)

if price_dup > 0:
    price = price.drop_duplicates(subset=["SETTLEMENTDATE"], keep="first")
if ei_dup > 0:
    ei = ei.drop_duplicates(subset=["SETTLEMENTDATE"], keep="first")
if x1_dup > 0:
    x1 = x1.drop_duplicates(subset=["SETTLEMENTDATE"], keep="first")

# =========================
# 6. 合并
# =========================
master = price.merge(ei, on="SETTLEMENTDATE", how="inner")
master = master.merge(x1, on="SETTLEMENTDATE", how="inner")

# =========================
# 7. 排序、删除缺失值
# =========================
master = master.sort_values("SETTLEMENTDATE").reset_index(drop=True)
master = master.dropna()

# =========================
# 8. 检查时间间隔是否一致
# =========================
time_diff = master["SETTLEMENTDATE"].diff().dropna()
if len(time_diff) > 0:
    print("最常见时间间隔:", time_diff.mode()[0])
    print("不同时间间隔种类数:", time_diff.nunique())

# =========================
# 9. 保存
# =========================
master.to_csv("master_table_28days.csv", index=False)

print("✅ master_table_28days.csv 已生成")
print("合并后总行数:", len(master))
print(master.head())
print(master.tail())
