import pandas as pd

# 用原始数据（不是clean）
scada = pd.read_csv('/Users/hope/Desktop/scada_28days.csv')
fuel = pd.read_csv('/Users/hope/Desktop/duid_with_fuel_fixed.csv')

# 合并
df = pd.merge(scada, fuel, on='DUID', how='left')

# 去掉 unknown
df = df[df['fuel_type'] != 'unknown']

# 汇总
grouped = df.groupby(['SETTLEMENTDATE', 'fuel_type'])['SCADAVALUE'].sum().reset_index()

# pivot
final = grouped.pivot(index='SETTLEMENTDATE', columns='fuel_type', values='SCADAVALUE')

# 填0
final = final.fillna(0)

# reset index
final = final.reset_index()

# 查看
print(final.head())

# 保存
final.to_csv('/Users/hope/Desktop/final_generation_28days.csv', index=False)

print("最终表已生成：final_generation_28days.csv")
