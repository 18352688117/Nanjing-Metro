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

# 4. 按月份聚合
monthly_flow = merged_df.resample("M", on="日期")["总客运量（万）"].mean().reset_index()
monthly_flow["月份"] = monthly_flow["日期"].dt.strftime("%Y-%m")

# 5. 绘制月度趋势图
plt.figure(figsize=(14, 6))
plt.plot(
    monthly_flow["月份"],
    monthly_flow["总客运量（万）"],
    marker="o",
    color="darkblue",
    linewidth=2
)

# 6. 标注峰值和谷值
max_idx = monthly_flow["总客运量（万）"].idxmax()
min_idx = monthly_flow["总客运量（万）"].idxmin()
plt.annotate(
    f'峰值：{monthly_flow.iloc[max_idx]["总客运量（万）"]:.1f}万',
    xy=(max_idx, monthly_flow.iloc[max_idx]["总客运量（万）"]),
    xytext=(max_idx-3, monthly_flow.iloc[max_idx]["总客运量（万）"]+10),
    arrowprops=dict(arrowstyle="->")
)

# 7. 美化并保存
plt.title("南京地铁月度平均客流趋势（2024.10-2025.10）", fontsize=12, pad=15)
plt.xlabel("月份", fontsize=11)
plt.ylabel("平均总客运量（万）", fontsize=11)
plt.xticks(rotation=45)
plt.grid(alpha=0.3)

# 保存路径与读取路径一致，确保能找到
save_path = "/Users/jiangjinxin/Desktop/11.1/月度客流趋势图.png"
plt.savefig(save_path, dpi=300, bbox_inches="tight")
plt.close()

print(f"月度客流趋势图已保存至：{save_path}")
