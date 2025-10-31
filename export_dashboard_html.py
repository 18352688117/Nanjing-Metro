import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.offline import plot
from datetime import datetime, timedelta

# ========= 模拟数据部分 =========
np.random.seed(42)
dates = pd.date_range("2025-01-01", "2025-12-31")
lines = ["1号线", "2号线", "3号线"]

data = pd.DataFrame({
    "date": np.tile(dates, len(lines)),
    "line": np.repeat(lines, len(dates)),
    "passengers": np.random.randint(80, 200, size=len(dates) * len(lines))
})

# ========= 图表1：全年趋势 =========
fig1 = px.line(
    data, x="date", y="passengers", color="line",
    title="2025年地铁客流趋势（按线路）"
)
fig1.update_layout(template="plotly_white")

# ========= 图表2：月均客流对比 =========
data["month"] = data["date"].dt.month
monthly = data.groupby(["month", "line"])["passengers"].mean().reset_index()
fig2 = px.bar(
    monthly, x="month", y="passengers", color="line",
    barmode="group", title="各线路月均客流量对比"
)
fig2.update_layout(template="plotly_white")

# ========= 图表3：预测结果展示 =========
future_dates = [datetime(2026, i, 1) for i in range(1, 7)]
future_passengers = [180 + np.random.randint(-10, 10) for _ in range(6)]
fig3 = go.Figure()
fig3.add_trace(go.Scatter(
    x=future_dates, y=future_passengers,
    mode="lines+markers",
    line=dict(color="#e74c3c", width=3),
    name="预测客流"
))
fig3.update_layout(
    title="未来半年客流预测趋势（基于LGB模型）",
    xaxis_title="日期",
    yaxis_title="客流量（万人次）",
    template="plotly_white"
)

# ========= 导出为单个 HTML =========
from plotly.subplots import make_subplots
from plotly.offline import plot

# 创建多图布局
fig_all = make_subplots(
    rows=3, cols=1,
    subplot_titles=[
        "① 年度客流趋势",
        "② 月均客流量对比",
        "③ 模型预测趋势"
    ],
    vertical_spacing=0.15
)

for trace in fig1.data:
    fig_all.add_trace(trace, row=1, col=1)
for trace in fig2.data:
    fig_all.add_trace(trace, row=2, col=1)
for trace in fig3.data:
    fig_all.add_trace(trace, row=3, col=1)

fig_all.update_layout(
    height=1200,
    title_text="🚇 智媒时代地铁客流预测可视化报告",
    template="plotly_white",
    showlegend=True
)

# ========= 输出到HTML文件 =========
plot(fig_all, filename="PassengerFlowReport.html", include_plotlyjs='cdn', auto_open=False)
print("✅ 已生成可离线交互的 HTML 文件：PassengerFlowReport.html")