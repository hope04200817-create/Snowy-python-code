import pandas as pd
import os
from nemosis import dynamic_data_compiler

# =========================
# 1. 参数设置（你可以改时间）
# =========================
start_time = "2023/01/01 00:00:00"
end_time = "2023/01/28 23:55:00"
region = "NSW1"

# =========================
# 2. 创建缓存文件夹
# =========================
cache_folder = "price_cache"
os.makedirs(cache_folder, exist_ok=True)

print("开始下载价格数据...")

# =========================
# 3. 下载 DISPATCHPRICE
# =========================
price_data = dynamic_data_compiler(
    start_time=start_time,
    end_time=end_time,
    table_name="DISPATCHPRICE",
    raw_data_location=cache_folder,
    select_columns=["SETTLEMENTDATE", "REGIONID", "INTERVENTION", "RRP"],
    filter_cols=["REGIONID", "INTERVENTION"],
    filter_values=([region], [0])
)

# =========================
# 4. 基本检查
# =========================
print("下载完成")
print("原始数据行数:", len(price_data))
print("列名:", price_data.columns)

if len(price_data) == 0:
    raise ValueError("下载数据为空，请检查时间或区域")

# =========================
# 5. 清洗
# =========================
price_data["SETTLEMENTDATE"] = pd.to_datetime(price_data["SETTLEMENTDATE"])
price_data = price_data.sort_values("SETTLEMENTDATE").reset_index(drop=True)

# 只保留需要的列
price_data = price_data[["SETTLEMENTDATE", "RRP"]].copy()

# 删除缺失值
price_data = price_data.dropna()

# =========================
# 6. 保存最终文件
# =========================
price_data.to_csv("price_28days.csv", index=False)

print("✅ price_28days.csv 已生成")
print(price_data.head())
print(price_data.tail())
print("总行数:", len(price_data))
