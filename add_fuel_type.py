import pandas as pd

# 读取 DUID 列表
duid = pd.read_csv('/Users/hope/Desktop/duid_list.csv')

# 定义分类函数
def classify_fuel(duid_name):
    duid_name = str(duid_name).upper()

    # wind
    if 'WF' in duid_name or 'WIND' in duid_name:
        return 'wind'

    # solar
    elif 'SF' in duid_name or 'SOLAR' in duid_name:
        return 'solar'

    # hydro
    elif 'HYDRO' in duid_name or 'TUMUT' in duid_name or 'SNOWY' in duid_name:
        return 'hydro'

    # gas
    elif ('GT' in duid_name or
          'CCGT' in duid_name or
          'OCGT' in duid_name or
          'GAS' in duid_name):
        return 'gas'

    # coal
    elif ('ERARING' in duid_name or
          'BAYSWATER' in duid_name or
          'LIDD' in duid_name or
          'YALL' in duid_name or
          'COAL' in duid_name):
        return 'coal'

    else:
        return 'unknown'

# 应用分类函数
duid['fuel_type'] = duid['DUID'].apply(classify_fuel)

# 查看前20行
print(duid.head(20))

# 保存结果
duid.to_csv('/Users/hope/Desktop/duid_with_fuel.csv', index=False)

print("已生成：duid_with_fuel.csv")
print("各类型数量如下：")
print(duid['fuel_type'].value_counts())
