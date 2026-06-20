import pandas as pd

# ===== 1. 读取数据 =====
df = pd.read_csv('/Users/hope/Desktop/final_generation_28days.csv')

# ===== 2. 清理数据（防负值）=====
cols = ['coal','gas','hydro','wind','solar']
df[cols] = df[cols].clip(lower=0)

# ===== 3. emission factors =====
coal_factor = 0.35
gas_factor = 0.20

# ===== 4. 计算总发电量 =====
df['total_gen'] = df[cols].sum(axis=1)

# ===== 5. 删除异常（避免除0）=====
df = df[df['total_gen'] > 0]

# ===== 6. 计算总排放 =====
df['total_emission'] = (
    df['coal'] * coal_factor +
    df['gas'] * gas_factor
)

# ===== 7. 计算 grid emission intensity =====
df['grid_EI'] = df['total_emission'] / df['total_gen']

# ===== 8. 保存结果 =====
df.to_csv('/Users/hope/Desktop/grid_emission_28days.csv', index=False)

# ===== 9. 打印检查 =====
print(df[['SETTLEMENTDATE','grid_EI']].head())

print("平均EI:", df['grid_EI'].mean())
print("最大EI:", df['grid_EI'].max())
print("最小EI:", df['grid_EI'].min())
