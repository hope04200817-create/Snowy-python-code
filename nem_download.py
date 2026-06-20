
from nemosis import dynamic_data_compiler

# 下载 28 天的机组发电数据
scada_28d = dynamic_data_compiler(
    start_time='2023/01/01 00:00:00',
    end_time='2023/01/29 00:00:00',
    table_name='DISPATCH_UNIT_SCADA',
    raw_data_location='/Users/hope/nem_data'
)

# 先在 Shell 里看前几行，确认成功
print(scada_28d.head())

# 保存到桌面
scada_28d.to_csv('/Users/hope/Desktop/scada_28days.csv', index=False)

print("28天的 DISPATCH_UNIT_SCADA 数据已经保存到桌面：scada_28days.csv")
