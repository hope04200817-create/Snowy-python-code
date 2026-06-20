import pandas as pd

# 读取已经汇总好的发电数据
df = pd.read_csv("final_generation_28days.csv")

# 处理 solar 负值
df['solar'] = df['solar'].clip(lower=0)

# 计算可再生发电量
renewable = df['wind'] + df['solar'] + df['hydro']

# 计算总发电量
total = renewable + df['coal'] + df['gas']

# 计算 X1
df['X1'] = renewable / total

# 保存结果
df[['SETTLEMENTDATE', 'X1']].to_csv("X1_renewable_penetration.csv", index=False)

print("X1计算完成！")
