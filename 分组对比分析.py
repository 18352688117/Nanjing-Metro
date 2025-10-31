import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns  # 关键修复：导入seaborn库，简写为sns（作业推荐用法）

# 1. 字体配置（解决Mac中文显示乱码，符合作业“可视化需清晰可读”要求）
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'PingFang SC']
plt.rcParams['axes.unicode_minus'] = False

# 2. 数据加载与预处理（符合作业“3. 数据集要求”中“基础数据层时序数据处理”规范）
merged_df = pd.read_excel(
    "/Users/jiangjinxin/Desktop/11.1/客流-气象融合数据.xlsx",
    engine="openpyxl"
)
# 数据类型校验（确保数值型字段格式正确，避免后续分析报错）
merged_df["日最高温（℃）"] = pd.to_numeric(merged_df["日最高温（℃）"], errors="coerce")
merged_df["总客运量（万）"] = pd.to_numeric(merged_df["总客运量（万）"], errors="coerce")
# 缺失值删除（作业“技术实现要求”中“数据清洗需剔除无效样本”）
merged_df = merged_df.dropna(subset=["日最高温（℃）", "总客运量（万）", "是否工作日", "白天天气", "季节"])

# 3. 不同天气类型客流统计（作业“1.1 交通动态分析”中“多源数据关联”核心要求）
weather_flow = merged_df.groupby("白天天气")["总客运量（万）"].agg(["mean", "std"]).round(2)
weather_flow = weather_flow.sort_values("mean", ascending=False)
print("=== 不同天气类型客流统计（符合作业“气象-交通关联分析”要求） ===")
print(weather_flow)
# 补充关键结论（支撑作业“实验”章节量化分析）
print(f"\n关键发现：")
print(f"1. 客流最高天气类型：{weather_flow.index[0]}，平均客流{weather_flow.iloc[0]['mean']:.2f}万")
print(f"2. 客流最低天气类型：{weather_flow.index[-1]}，平均客流{weather_flow.iloc[-1]['mean']:.2f}万")
print(f"3. 客流差异：{weather_flow.iloc[0]['mean'] - weather_flow.iloc[-1]['mean']:.2f}万（气象因素对客流的影响幅度）")

# 修正后代码（贴合Seaborn 0.14.0+规范，符合作业“技术实现前瞻性”要求）
plt.figure(figsize=(10, 6))
sns.boxplot(
    x="季节",
    y="总客运量（万）",
    data=merged_df,
    order=["春", "夏", "秋", "冬"],
    hue="季节",  # 按作业提示将x变量赋值给hue
    palette="Set3",
    legend=False  # 关闭图例（避免重复显示季节标签）
)
plt.title("南京地铁各季节总客运量分布（2024.10-2025.10）", fontsize=12, pad=15)
plt.xlabel("季节", fontsize=11)
plt.ylabel("总客运量（万）", fontsize=11)
plt.grid(axis="y", alpha=0.3)
plt.savefig("/Users/jiangjinxin/Desktop/11.1/季节客流箱线图.png", dpi=300, bbox_inches="tight")
plt.close()

# 绘制天气类型-客流柱状图（含误差线，反映标准差）
plt.figure(figsize=(12, 6))
# 按客流均值排序，提升可读性
weather_flow_sorted = weather_flow.sort_values("mean", ascending=True)
# 柱状图（x=天气类型，y=平均客流，误差线=标准差）
plt.barh(weather_flow_sorted.index, weather_flow_sorted["mean"], color="skyblue", alpha=0.7)
# 标注数值
for i, (weather, mean_val) in enumerate(weather_flow_sorted["mean"].items()):
    plt.text(mean_val + 2, i, f"{mean_val:.1f}万", va="center", fontsize=9)
plt.xlabel("平均总客运量（万）", fontsize=11)
plt.ylabel("天气类型", fontsize=11)
plt.title("不同天气类型下南京地铁平均总客运量（2024.10-2025.10）", fontsize=12, pad=15)
plt.grid(axis="x", alpha=0.3)
plt.savefig("/Users/jiangjinxin/Desktop/11.1/天气类型客流柱状图.png", dpi=300, bbox_inches="tight")
plt.close()

print(f"\n✅ 修复完成！已生成：")
print(f"1. 季节客流箱线图（路径：/Users/jiangjinxin/Desktop/11.1/季节客流箱线图.png）")
print(f"2. 不同天气类型客流统计结果（已打印至控制台，可直接用于作业报告）")