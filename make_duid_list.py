import pandas as pd

# 直接读取原始数据（不是clean版本）
scada = pd.read_csv('/Users/hope/Desktop/scada_28days.csv')

# 提取所有不重复的 DUID
duid_list = pd.DataFrame(scada['DUID'].dropna().unique(), columns=['DUID'])

# 排序
duid_list = duid_list.sort_values('DUID')

# 查看前几行
print(duid_list.head(20))

# 保存
duid_list.to_csv('/Users/hope/Desktop/duid_list.csv', index=False)

print("DUID 清单已保存到桌面：duid_list.csv")
print("DUID 总数为：", len(duid_list))
