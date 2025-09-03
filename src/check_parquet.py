import pandas as pd

# 读取parquet文件
df = pd.read_parquet('aime.parquet')

# 打印列名
print("列名:")
print(df.columns.tolist())

# 打印前几行数据的结构
print("\n前3行数据示例:")
print(df.head(3))



