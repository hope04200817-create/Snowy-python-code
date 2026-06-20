import pandas as pd

# 原始分类结果
duid = pd.read_csv('/Users/hope/Desktop/duid_with_fuel.csv')

# 人工修正表
fix = pd.read_csv('/Users/hope/Desktop/manual_fix.csv')

# 合并
duid = pd.merge(duid, fix, on='DUID', how='left', suffixes=('', '_fix'))

# 如果人工修正表里有值，就优先用人工修正
duid['fuel_type'] = duid['fuel_type_fix'].combine_first(duid['fuel_type'])

# 只保留最终两列
duid = duid[['DUID', 'fuel_type']]

# 保存
duid.to_csv('/Users/hope/Desktop/duid_with_fuel_fixed.csv', index=False)

print("已生成：duid_with_fuel_fixed.csv")
print(duid['fuel_type'].value_counts())
