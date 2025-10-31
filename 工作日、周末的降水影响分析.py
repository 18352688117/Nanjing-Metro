import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'PingFang SC']
plt.rcParams['axes.unicode_minus'] = False

# 读取数据
file_path = "/Users/jiangjinxin/Desktop/11.1/客流-气象融合数据.xlsx"
merged_df = pd.read_excel(
    file_path,
    engine="openpyxl"
)
print(f"成功读取文件：{file_path}")

# 衍生"是否降水"特征（核心修复）
rain_types = ["小雨", "中雨", "大雨", "暴雨", "大暴雨"]
merged_df["是否降水"] = merged_df["白天天气"].apply(lambda x: 1 if x in rain_types else 0)

# 衍生"是否工作日"特征
merged_df["是否工作日"] = merged_df["星期"].apply(lambda x: 1 if x <= 5 else 0)

# 1. 按“是否工作日”和“是否降水”分组
group_data = merged_df.groupby(["是否工作日", "是否降水"])["总客运量（万）"].mean().reset_index()
# 映射中文标签
group_data["是否工作日"] = group_data["是否工作日"].map({1: "工作日", 0: "周末"})
group_data["是否降水"] = group_data["是否降水"].map({1: "降水天", 0: "非降水天"})

# 2. 绘制分组柱状图
plt.figure(figsize=(10, 6))
sns.barplot(
    data=group_data,
    x="是否工作日",
    y="总客运量（万）",
    hue="是否降水",  # 按“是否降水”分组
    palette=["#87CEEB", "#FFB6C1"]
)

# 3. 标注均值
for i, row in enumerate(group_data.itertuples()):
    plt.text(
        i%2 - 0.15 + (i//2)*1,  # x轴位置调整
        row._3 + 3,  # y轴位置
        f"{row._3:.1f}万",
        ha="center"
    )

# 4. 美化
plt.title("工作日/周末的降水对客流的影响对比", fontsize=12, pad=15)
plt.xlabel("日期类型", fontsize=11)
plt.ylabel("平均总客运量（万）", fontsize=11)
plt.grid(axis="y", alpha=0.3)
plt.savefig("/Users/jiangjinxin/Desktop/11.1/降水-工作日客流对比图.png", dpi=300, bbox_inches="tight")
plt.close()

print("降水-工作日客流对比图已生成")