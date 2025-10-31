import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns  # 核心修复：导入seaborn库并简写为sns

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'PingFang SC']
plt.rcParams['axes.unicode_minus'] = False

# 1. 读取数据
file_path = "/Users/jiangjinxin/Desktop/11.1/客流-气象融合数据.xlsx"
merged_df = pd.read_excel(
    file_path,
    engine="openpyxl"
)
print(f"成功读取文件：{file_path}")

# 2. 确保特征存在（若数据中没有"是否降水"等特征，先衍生）
if "是否降水" not in merged_df.columns:
    rain_types = ["小雨", "中雨", "大雨", "暴雨", "大暴雨"]
    merged_df["是否降水"] = merged_df["白天天气"].apply(lambda x: 1 if x in rain_types else 0)
if "是否工作日" not in merged_df.columns:
    merged_df["是否工作日"] = merged_df["星期"].apply(lambda x: 1 if x <= 5 else 0)

# 3. 绘制散点图+回归线（温度与客流关系）
plt.figure(figsize=(10, 6))
sns.regplot(  # 现在sns已定义，可正常使用
    data=merged_df,
    x="日最高温（℃）",
    y="总客运量（万）",
    scatter_kws={"alpha": 0.5, "color": "lightblue"},  # 散点透明化
    line_kws={"color": "red", "linewidth": 2},  # 回归线
    ci=95  # 95%置信区间
)

# 4. 分区统计（低温/适温/高温）
bins = [-10, 10, 25, 40]
labels = ["低温（≤10℃）", "适温（10-25℃）", "高温（≥25℃）"]
merged_df["温度区间"] = pd.cut(merged_df["日最高温（℃）"], bins=bins, labels=labels)
temp_group = merged_df.groupby("温度区间")["总客运量（万）"].mean().round(1)

# 5. 标注区间均值
for i, (label, mean_val) in enumerate(temp_group.items()):
    plt.text(
        [5, 18, 30][i],  # x轴位置
        mean_val + 5,    # y轴位置
        f"{label}：{mean_val}万",
        ha="center",
        bbox=dict(facecolor="white", alpha=0.8)
    )

# 6. 美化并保存
plt.title("日最高温与总客运量的关系（含回归线）", fontsize=12, pad=15)
plt.xlabel("日最高温（℃）", fontsize=11)
plt.ylabel("总客运量（万）", fontsize=11)
plt.grid(alpha=0.3)

save_path = "/Users/jiangjinxin/Desktop/11.1/温度-客流散点图.png"
plt.savefig(save_path, dpi=300, bbox_inches="tight")
plt.close()

print(f"温度-客流散点图已保存至：{save_path}")