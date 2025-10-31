import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS']  # 解决中文显示问题（Mac）

# 1. 读取标准化数据
flow_df = pd.read_excel(
    "/Users/jiangjinxin/Desktop/11.1/标准化客流数据（精准年份）.xlsx",
    engine="openpyxl"
)
weather_df = pd.read_excel(
    "/Users/jiangjinxin/Desktop/11.1/标准化天气数据.xlsx",
    engine="openpyxl"
)

# 2. 确保两个DataFrame的日期格式一致（都转为datetime）
print("=== 日期格式处理 ===")
flow_df["日期"] = pd.to_datetime(flow_df["日期"], errors='coerce')  # 转为datetime，错误值设为NaT
weather_df["日期"] = pd.to_datetime(weather_df["日期"], errors='coerce')  # 转为datetime，错误值设为NaT

# 检查并移除无效日期
flow_invalid = flow_df["日期"].isna().sum()
weather_invalid = weather_df["日期"].isna().sum()
if flow_invalid > 0:
    print(f"客流数据中发现{flow_invalid}个无效日期，已移除")
    flow_df = flow_df.dropna(subset=["日期"])
if weather_invalid > 0:
    print(f"气象数据中发现{weather_invalid}个无效日期，已移除")
    weather_df = weather_df.dropna(subset=["日期"])

# 3. 按“日期”内连接（只保留两边都有数据的日期）
merged_df = pd.merge(
    flow_df, weather_df,
    on="日期",
    how="inner"  # 关键：确保每一行都有完整的客流+气象数据
)

# 4. 处理融合后的数据（缺失值+异常值）
print("\n=== 融合数据预处理 ===")
# 4.1 缺失值处理（各线路客流可能有缺失，用0填充）
merged_df = merged_df.fillna(0)  # 线路客流缺失→视为0
print(f"融合后数据总行数：{len(merged_df)}")
print(f"缺失值情况：\n{merged_df.isnull().sum().sum()}个（已填充）")

# 4.2 生成时间特征
merged_df["星期"] = merged_df["日期"].dt.dayofweek + 1  # 1=周一，7=周日
merged_df["是否工作日"] = merged_df["星期"].apply(lambda x: 1 if x <= 5 else 0)  # 1=工作日，0=周末
merged_df["月份"] = merged_df["日期"].dt.month
merged_df["季节"] = np.where(
    merged_df["月份"] == 12,  # 12月为冬季
    "冬",
    # 其他月份按季节划分
    pd.cut(
        merged_df["月份"],
        bins=[0, 2, 5, 8, 11],
        labels=["冬", "春", "夏", "秋"]
    )
)

# 验证季节划分结果
print("\n=== 季节划分验证 ===")
season_verify = merged_df.groupby(["月份", "季节"]).size().reset_index(name="数据条数")
print(season_verify)

# 5. 保存融合后的数据
merged_path = "/Users/jiangjinxin/Desktop/11.1/客流-气象融合数据.xlsx"
merged_df.to_excel(merged_path, index=False, engine="openpyxl")
print(f"\n✅ 最终融合数据已保存至：{merged_path}")
print("\n融合数据核心字段预览：")
print(merged_df[["日期", "总客运量（万）", "日最高温（℃）", "白天天气", "是否工作日", "季节"]].head(3))
