import pandas as pd
import matplotlib.pyplot as plt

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

line_cols = ["1号线","2号线","3号线","4号线","5号线","7号线","10号线","S1号线","S3号线","S6号线","S7号线","S8号线","S9号线"]

# 计算各线路平均占比
line_avg = merged_df[line_cols].mean()
line_avg = line_avg / line_avg.sum()  # 归一化到100%

# 绘制饼图
plt.figure(figsize=(8, 8))
plt.pie(
    line_avg,
    labels=line_avg.index,
    autopct="%1.1f%%",  # 显示百分比
    startangle=90,
    colors=sns.color_palette("Set3", len(line_cols))
)
plt.title("南京地铁各线路客流平均占比", fontsize=12, pad=15)
plt.axis("equal")  # 正圆形
plt.savefig("/Users/jiangjinxin/Desktop/11.1/线路客流占比饼图.png", dpi=300, bbox_inches="tight")
plt.close()

print("线路客流占比饼图已生成，可观察各线路的客流贡献结构")