import pandas as pd

# 1. 读取文件
df = pd.read_csv("emission_difference_multi_lags.csv")

# 2. 定义要检验的列
lags = ["1h", "4h", "8h"]

# 3. 建一个空列表，用来存结果
results = []

# 4. 循环计算每个时间间隔的指标
for lag in lags:
    col = f"y_{lag}"

    # 去掉空值
    temp = df[col].dropna()

    # 平均值
    mean_y = temp.mean()

    # 中位数
    median_y = temp.median()

    # 标准差
    std_y = temp.std()

    # 正值比例（y > 0）
    positive_ratio = (temp > 0).mean()

    # 负值比例（y < 0）
    negative_ratio = (temp < 0).mean()

    # 记录到列表
    results.append({
        "lag": lag,
        "mean_y": mean_y,
        "median_y": median_y,
        "std_y": std_y,
        "positive_ratio": positive_ratio,
        "negative_ratio": negative_ratio,
        "n_obs": len(temp)
    })

# 5. 转成 DataFrame
results_df = pd.DataFrame(results)

# 6. 打印结果
print("=== Robustness Check Results ===")
print(results_df)

# 7. 判断是否稳健
all_positive = all(results_df["mean_y"] > 0)
all_negative = all(results_df["mean_y"] < 0)

if all_positive:
    conclusion = "Robust: all mean_y are positive, suggesting emissions reduction potential is consistent across lags."
elif all_negative:
    conclusion = "Robust: all mean_y are negative, suggesting no emissions reduction potential across lags."
else:
    conclusion = "Not robust: the sign of mean_y changes across lags, indicating results are sensitive to time-lag assumptions."

print("\n=== Robustness Conclusion ===")
print(conclusion)

# 8. 保存稳健性检验结果表
results_df.to_csv("robustness_check_results.csv", index=False)

# 9. 把结论保存成 txt 文件
with open("robustness_conclusion.txt", "w", encoding="utf-8") as f:
    f.write(conclusion)

print("\nResults saved as:")
print("- robustness_check_results.csv")
print("- robustness_conclusion.txt")
