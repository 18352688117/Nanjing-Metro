import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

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

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# 1. 计算客流异常值（基于3σ原则）
flow_mean = merged_df["总客运量（万）"].mean()
flow_std = merged_df["总客运量（万）"].std()
merged_df["是否异常"] = merged_df["总客运量（万）"].apply(
    lambda x: 1 if abs(x - flow_mean) > 3*flow_std else 0
)
abnormal_dates = merged_df[merged_df["是否异常"] == 1][["日期", "总客运量（万）", "白天天气", "是否工作日"]]

# 2. 绘制异常值标记图
plt.figure(figsize=(14, 6))
# 正常数据
plt.plot(
    merged_df["日期"],
    merged_df["总客运量（万）"],
    color="lightgray",
    alpha=0.7,
    label="正常客流"
)
# 异常数据（红色标记）
plt.scatter(
    abnormal_dates["日期"],
    abnormal_dates["总客运量（万）"],
    color="red",
    s=50,  # 点大小
    label="异常客流（3σ外）"
)

# 3. 标注异常日期原因
for _, row in abnormal_dates.iterrows():
    plt.annotate(
        f'{row["日期"].strftime("%m-%d")}：{row["总客运量（万）"]:.1f}万\n天气：{row["白天天气"]}',
        xy=(row["日期"], row["总客运量（万）"]),
        xytext=(row["日期"] + pd.Timedelta(days=5), row["总客运量（万）"]),
        arrowprops=dict(arrowstyle="->"),
        fontsize=9
    )

# 4. 美化
plt.title("南京地铁客流异常值检测（3σ原则）", fontsize=12, pad=15)
plt.xlabel("日期", fontsize=11)
plt.ylabel("总客运量（万）", fontsize=11)
plt.legend()
plt.grid(alpha=0.3)
plt.savefig("/Users/jiangjinxin/Desktop/11.1/客流异常值检测图.png", dpi=300, bbox_inches="tight")
plt.close()

print(f"客流异常值检测图已生成，共发现{len(abnormal_dates)}个异常日期")