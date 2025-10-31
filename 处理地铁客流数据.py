import pandas as pd
import re
from datetime import datetime

# 1. 核心配置（严格匹配目标规则）
TARGET_RULE = {
    "2024年": {"start": (10, 15), "end": (12, 31)},  # 10.15-12.31 → 2024年
    "2025年": {"start": (1, 1), "end": (10, 14)}  # 1.1-10.14 → 2025年
}
INPUT_FILE = "/Users/jiangjinxin/Desktop/11.1/南京地铁线路每日客流.txt"  # 输入路径
OUTPUT_FILE = "/Users/jiangjinxin/Desktop/11.1/标准化客流数据（精准年份）.xlsx"  # 输出路径

# 2. 读取原始文本（保留所有非空行）
with open(INPUT_FILE, "r", encoding="utf-8") as f:
    lines = [line.strip() for line in f.readlines() if line.strip()]
print(f"原始数据共{len(lines)}条有效记录（已过滤空行）")


# 3. 定义年份判断函数（严格按规则匹配）
def get_year_by_rule(month, day):
    """
    根据“月-日”匹配年份：
    - 10月15日-12月31日 → 2024年
    - 1月1日-10月14日 → 2025年
    - 超出则返回None（无效日期）
    """
    # 匹配2024年区间（10.15-12.31）
    if (month == 10 and day >= 15) or (month > 10):
        return 2024
    # 匹配2025年区间（1.1-10.14）
    elif (month >= 1 and day >= 1) and (month == 10 and day <= 14) or (month < 10):
        return 2025
    # 超出目标范围（如10.14之前的2024年、10.15之后的2025年）
    else:
        return None


# 4. 逐行提取并验证数据
flow_data = []
error_log = []

for line_num, line in enumerate(lines, 1):
    # 4.1 提取“月-日”（如“10月15日”“3月8日”）
    date_match = re.search(r'(\d{1,2}月\d{1,2}日)', line)
    if not date_match:
        error_log.append(f"第{line_num}行：未找到“X月X日”格式日期，内容：{line[:50]}...")
        continue
    md_str = date_match.group(1)

    # 4.2 解析月、日（处理1-2位数字）
    try:
        month = int(re.search(r'(\d{1,2})月', md_str).group(1))
        day = int(re.search(r'(\d{1,2})日', md_str).group(1))
    except Exception as e:
        error_log.append(f"第{line_num}行：日期解析失败（{md_str}），错误：{str(e)}，内容：{line[:50]}...")
        continue

    # 4.3 按规则匹配年份（核心修正）
    year = get_year_by_rule(month, day)
    if year is None:
        error_log.append(f"第{line_num}行：日期超出目标范围（{md_str}），需在2024.10.15-2025.10.14内，内容：{line[:50]}...")
        continue

    # 4.4 生成标准日期并验证
    try:
        full_date = datetime(year, month, day)
        date_std = full_date.strftime("%Y-%m-%d")
    except ValueError as e:
        error_log.append(f"第{line_num}行：无效日期（{year}年{md_str}），错误：{str(e)}，内容：{line[:50]}...")
        continue

    # 4.5 提取总客运量（确保匹配“客运量XXX”格式）
    total_match = re.search(r'客运量(\d+\.?\d*)', line)
    total_flow = float(total_match.group(1)) if total_match else None
    if total_flow is None:
        error_log.append(f"第{line_num}行：未提取到总客运量，内容：{line[:50]}...")
        continue

    # 4.6 提取各线路客流（覆盖1-9号线、S1-S9号线）
    line_pattern = re.compile(r'([1-9S]\d*号线)(\d+\.?\d*)')
    line_flows = {line: float(flow) for line, flow in line_pattern.findall(line)}

    # 4.7 整理数据行
    row = {"日期": date_std, "总客运量（万）": total_flow}
    row.update(line_flows)
    flow_data.append(row)

# 5. 转为DataFrame并按日期正序排列
flow_df = pd.DataFrame(flow_data)
flow_df["日期"] = pd.to_datetime(flow_df["日期"])  # 转为datetime格式
flow_df = flow_df.sort_values("日期").reset_index(drop=True)  # 强制正序（2024.10.15→2025.10.14）

# 6. 数据质量验证（输出关键信息）
print("\n=== 数据处理结果验证 ===")
if not flow_df.empty:
    # 日期范围验证
    min_date = flow_df["日期"].min().strftime("%Y-%m-%d")
    max_date = flow_df["日期"].max().strftime("%Y-%m-%d")
    print(f"目标日期范围：2024-10-15 ~ 2025-10-14")
    print(f"实际覆盖范围：{min_date} ~ {max_date}")

    # 年份分布验证
    year_2024 = len(flow_df[flow_df["日期"].dt.year == 2024])
    year_2025 = len(flow_df[flow_df["日期"].dt.year == 2025])
    print(f"2024年数据条数（10.15-12.31）：{year_2024}")
    print(f"2025年数据条数（1.1-10.14）：{year_2025}")
    print(f"有效数据总条数：{len(flow_df)}")

    # 样本验证（前5条2024年，后5条2025年）
    print(f"\n✅ 2024年数据样本（最早5天）：")
    print(flow_df[flow_df["日期"].dt.year == 2024][["日期", "总客运量（万）"]].head())
    print(f"\n✅ 2025年数据样本（最新5天）：")
    print(flow_df[flow_df["日期"].dt.year == 2025][["日期", "总客运量（万）"]].tail())
else:
    print("⚠️ 未提取到有效数据，请检查原始文本中是否有符合格式的日期！")

# 7. 异常日志输出
if error_log:
    print(f"\n=== 异常数据汇总（共{len(error_log)}条） ===")
    for log in error_log[:3]:  # 打印前3条，避免过长
        print(log)
    if len(error_log) > 3:
        print(f"... 还有{len(error_log) - 3}条异常未显示，可查看全部日志定位问题")
else:
    print("\n=== 无异常数据！所有日期均严格匹配年份规则 ===")

# 8. 保存最终结果
flow_df.to_excel(OUTPUT_FILE, index=False, engine="openpyxl")
print(f"\n📁 数据已保存至：{OUTPUT_FILE}")
print("💡 关键说明：")
print("   1. 年份规则：10.15-12.31→2024年，1.1-10.14→2025年")
print("   2. 数据顺序：已按“2024.10.15→2025.10.14”正序排列")
print("   3. 字段包含：日期、总客运量、各线路客流（直接用于后续分析）")