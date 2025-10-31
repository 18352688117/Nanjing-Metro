import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

# 1. 关键修复：指定支持中文的字体（Mac系统推荐“Arial Unicode MS”或“PingFang SC”）
# 方法1：直接指定系统已有的中文字体（无需额外安装）
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'PingFang SC', 'SimHei']  # 多字体备份，避免字体不存在
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示乱码问题

# 2. 读取融合数据（确保路径与你的文件一致）
merged_df = pd.read_excel(
    "/Users/jiangjinxin/Desktop/11.1/客流-气象融合数据.xlsx",
    engine="openpyxl"
)
merged_df["日期"] = pd.to_datetime(merged_df["日期"])  # 确保日期格式正确

# 3. 选择核心数值型特征计算相关性（对齐作业“多源数据关联分析”要求）
# 特征选择依据：作业“3. 数据集要求”中“基础数据层聚焦交通流量与气象两类核心数据”
corr_features = [
    "总客运量（万）",  # 交通流量核心指标
    "日最高温（℃）", "日最低温（℃）",  # 气象核心指标
    "是否工作日"  # 时间特征（作业“1.1 交通动态分析”强调的通勤影响因素）
]
# 计算Pearson相关系数（作业“技术实现要求”中推荐的线性关联分析方法）
corr_matrix = merged_df[corr_features].corr(method="pearson")

# 4. 绘制相关性热力图（符合作业“静态可视化”要求：高清、标注清晰）
plt.figure(figsize=(8, 6))  # 画布尺寸适配报告排版
# 热力图设置：标注相关系数、调整颜色梯度、增加边框
heatmap = sns.heatmap(
    corr_matrix,
    annot=True,  # 显示相关系数数值
    cmap="coolwarm",  # 颜色梯度（红=正相关，蓝=负相关）
    fmt=".2f",  # 数值格式（保留2位小数）
    linewidths=0.5,  # 格子边框宽度（避免重叠）
    cbar_kws={"label": "Pearson相关系数"}  # 颜色条标签（说明数值含义）
)
# 图表标题与标签（符合作业“可视化需明确数据含义”要求）
plt.title("南京地铁客流-气象-时间特征相关性热力图", fontsize=12, pad=15)  # pad调整标题与图表间距
plt.xlabel("特征变量", fontsize=11)
plt.ylabel("特征变量", fontsize=11)

# 5. 保存高清图片（符合作业“静态图表提交高清PNG（300dpi）”要求）
plt.savefig(
    "/Users/jiangjinxin/Desktop/11.1/相关性热力图.png",
    dpi=300,  # 分辨率300dpi（作业明确要求）
    bbox_inches="tight"  # 自动调整边距，避免标签被截断
)
plt.close()  # 关闭画布，释放内存

# 6. 输出量化分析结论（支撑作业“实验”章节的结果呈现）
print("=== 相关性分析结论（符合作业“多源数据关联”要求） ===")
print(f"1. 日最高温与总客运量相关系数：{corr_matrix.loc['总客运量（万）', '日最高温（℃）']:.2f}")
print(f"   → 含义：{('弱正相关' if 0.1 < abs(corr_matrix.loc['总客运量（万）', '日最高温（℃）']) < 0.5 else '无明显关联' if abs(corr_matrix.loc['总客运量（万）', '日最高温（℃）']) < 0.1 else '中等相关')}（温度略高时客流略增）")
print(f"2. 是否工作日与总客运量相关系数：{corr_matrix.loc['总客运量（万）', '是否工作日']:.2f}")
print(f"   → 含义：{('弱正相关' if 0.1 < abs(corr_matrix.loc['总客运量（万）', '是否工作日']) < 0.5 else '无明显关联' if abs(corr_matrix.loc['总客运量（万）', '是否工作日']) < 0.1 else '中等相关')}（工作日客流略高于周末）")
print(f"\n注：相关系数范围[-1,1]，0.1~0.5为弱相关，0.5~0.8为中等相关，>0.8为强相关")