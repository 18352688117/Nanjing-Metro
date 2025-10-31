import pandas as pd
import matplotlib.pyplot as plt

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'PingFang SC']
plt.rcParams['axes.unicode_minus'] = False

# 1. 手动确认文件路径和名称
file_path = "/Users/jiangjinxin/Desktop/11.1/客流-气象融合数据.xlsx"

# 2. 尝试读取文件（添加异常处理，避免直接报错）
try:
    merged_df = pd.read_excel(
        file_path,
        engine="openpyxl"
    )
    print(f"成功读取文件：{file_path}")
except FileNotFoundError:
    # 若读取失败，打印当前目录下的文件列表，帮助定位
    import os
    current_dir = os.path.dirname(file_path)
    print(f"未找到文件：{file_path}")
    print(f"当前目录下的文件列表：{os.listdir(current_dir)}")
    exit()  # 读取失败则退出，避免后续报错

# 3. 确保日期格式正确
merged_df["日期"] = pd.to_datetime(merged_df["日期"])

# 4. 按星期分组统计
weekday_flow = merged_df.groupby("星期")["总客运量（万）"].agg(["mean", "std"]).reset_index()
weekday_flow["星期名称"] = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]  # 映射中文

# 5. 绘制星期客流对比图
plt.figure(figsize=(10, 6))
# 柱状图+误差线（均值±标准差）
plt.bar(
    weekday_flow["星期名称"],
    weekday_flow["mean"],
    yerr=weekday_flow["std"],
    capsize=5,
    color=["#87CEEB"]*5 + ["#FFB6C1"]*2  # 工作日（蓝）vs 周末（粉）
)

# 6. 标注均值
for i, row in weekday_flow.iterrows():
    plt.text(i, row["mean"]+5, f"{row['mean']:.1f}万", ha="center")

# 7. 美化
plt.title("南京地铁分星期平均客流（工作日vs周末对比）", fontsize=12, pad=15)
plt.xlabel("星期", fontsize=11)
plt.ylabel("平均总客运量（万）", fontsize=11)
plt.grid(axis="y", alpha=0.3)
plt.savefig("/Users/jiangjinxin/Desktop/11.1/星期客流对比图.png", dpi=300, bbox_inches="tight")
plt.close()

print("星期客流对比图已生成")