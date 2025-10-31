import dash
from dash import dcc, html, Input, Output, State
import dash_bootstrap_components as dbc
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import pickle
from datetime import datetime, timedelta
import base64
import os
import sklearn
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

print("🚀 开始启动Dash应用...")

# 初始化应用
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.FLATLY],
    title="南京地铁客流分析预测系统"
)
server = app.server

# 颜色配置
COLORS = {
    'primary': '#2E86AB',
    'secondary': '#A23B72',
    'success': '#18BC9C',
    'warning': '#F39C12',
    'danger': '#E74C3C',
    'dark': '#2C3E50',
    'light': '#ECF0F1',
    'background': '#FFFFFF',
    'card_bg': '#F8F9FA',
    'info': '#17A2B8'
}


# 图片转base64函数
def img_to_base64(img_path):
    """将图片转换为base64编码"""
    try:
        if os.path.exists(img_path):
            with open(img_path, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
        else:
            print(f"图片文件不存在: {img_path}")
            # 创建占位图片
            return "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
    except Exception as e:
        print(f"图片加载错误 {img_path}: {e}")
        return "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="


# 加载静态图片
image_paths = {
    "monthly_trend": "/Users/jiangjinxin/Desktop/11.1/月度客流趋势图.png",
    "weekday_comparison": "/Users/jiangjinxin/Desktop/11.1/星期客流对比图.png",
    "weather_bar": "/Users/jiangjinxin/Desktop/11.1/天气类型客流柱状图.png",
    "temp_scatter": "/Users/jiangjinxin/Desktop/11.1/温度-客流散点图.png",
    "rain_workday": "/Users/jiangjinxin/Desktop/11.1/降水-工作日客流对比图.png",
    "line_pie": "/Users/jiangjinxin/Desktop/11.1/线路客流占比饼图.png"
}

image_data = {name: img_to_base64(path) for name, path in image_paths.items()}


# 创建并训练一个简单的预测模型（如果pkl文件不可用）
def create_fallback_model():
    """创建备用预测模型"""
    print("🔄 创建备用预测模型...")

    # 生成训练数据
    np.random.seed(42)
    n_samples = 1000

    # 模拟真实数据分布
    X_train = np.column_stack([
        np.random.normal(25, 8, n_samples),  # 温度
        np.random.choice([0, 1], n_samples, p=[0.7, 0.3]),  # 是否降水
        np.random.randint(0, 7, n_samples),  # 星期
        np.random.randint(1, 13, n_samples),  # 月份
        np.random.choice([0, 1], n_samples, p=[0.3, 0.7])  # 是否工作日
    ])

    # 模拟客流（基于真实逻辑）
    y_train = (
            300 +
            (X_train[:, 0] - 25) * 2 +  # 温度影响
            X_train[:, 1] * -50 +  # 降水影响
            (X_train[:, 2] == 5) * -80 +  # 周六影响
            (X_train[:, 2] == 6) * -100 +  # 周日影响
            (X_train[:, 3] == 1) * 50 +  # 1月旺季
            (X_train[:, 3] == 7) * 30 +  # 7月旺季
            (X_train[:, 3] == 10) * 40 +  # 10月旺季
            np.random.normal(0, 20, n_samples)  # 随机噪声
    )

    # 创建并训练模型
    model = Pipeline([
        ('scaler', StandardScaler()),
        ('rf', RandomForestRegressor(n_estimators=100, random_state=42))
    ])

    model.fit(X_train, y_train)
    print("✅ 备用模型训练完成!")
    return model


# 加载或创建预测模型
def load_prediction_model():
    """加载预测模型，如果失败则创建备用模型"""
    model_path = "/Users/jiangjinxin/Desktop/11.1/lgb_model.pkl"

    try:
        if os.path.exists(model_path):
            print(f"📁 尝试加载模型: {model_path}")
            with open(model_path, "rb") as f:
                model = pickle.load(f)
            print("✅ LightGBM模型加载成功!")
            return model, "LightGBM模型"
        else:
            print("❌ 模型文件不存在")
    except Exception as e:
        print(f"❌ 模型加载失败: {e}")

    # 如果加载失败，创建备用模型
    fallback_model = create_fallback_model()
    return fallback_model, "备用随机森林模型"


# 加载模型
prediction_model, model_type = load_prediction_model()

# 创建示例数据
print("📊 创建示例数据...")
dates = pd.date_range("2024-10-15", "2025-10-15", freq='D')
merged_df = pd.DataFrame({
    "日期": dates,
    "总客运量（万）": np.random.normal(300, 50, len(dates)),
    "1号线": np.random.normal(60, 10, len(dates)),
    "2号线": np.random.normal(55, 8, len(dates)),
    "3号线": np.random.normal(50, 7, len(dates)),
    "4号线": np.random.normal(30, 5, len(dates)),
    "5号线": np.random.normal(40, 6, len(dates)),
    "7号线": np.random.normal(35, 5, len(dates)),
    "10号线": np.random.normal(25, 4, len(dates)),
    "S1号线": np.random.normal(15, 3, len(dates)),
    "S3号线": np.random.normal(12, 2, len(dates)),
    "S6号线": np.random.normal(8, 1, len(dates)),
    "S7号线": np.random.normal(5, 1, len(dates)),
    "S8号线": np.random.normal(18, 2, len(dates)),
    "S9号线": np.random.normal(3, 1, len(dates)),
    "日最高温（℃）": np.random.normal(25, 8, len(dates)),
    "星期": [d.weekday() for d in dates],
    "月份": [d.month for d in dates],
    "是否工作日": [1 if d.weekday() < 5 else 0 for d in dates],
    "是否降水": np.random.choice([0, 1], len(dates), p=[0.7, 0.3])
})

# 数据预处理
merged_df["日期_str"] = merged_df["日期"].dt.strftime("%Y-%m-%d")
weekday_map = {0: "周一", 1: "周二", 2: "周三", 3: "周四", 4: "周五", 5: "周六", 6: "周日"}
merged_df["星期名称"] = merged_df["星期"].map(weekday_map)

# 获取线路列
line_columns = [col for col in merged_df.columns if '号线' in col]

print("✅ 数据准备完成")

# 应用布局
app.layout = dbc.Container([
    # 标题栏
    dbc.Row([
        dbc.Col([
            html.H1("🚇 南京地铁客流分析预测系统",
                    className="text-center mb-4",
                    style={'color': COLORS['dark'], 'fontWeight': 'bold'}),
            html.P("基于多源数据融合的客流分析与预测",
                   className="text-center mb-4",
                   style={'color': COLORS['secondary'], 'fontSize': '1.2rem'})
        ], width=12)
    ], className="mb-4", style={'backgroundColor': COLORS['light'], 'padding': '20px', 'borderRadius': '10px'}),

    # 第一行：实时客流监测
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("📈 实时客流监测 (2024-10-15 至 2025-10-15)",
                               style={'backgroundColor': COLORS['primary'], 'color': 'white', 'fontSize': '1.1rem'}),
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            html.Label("选择时间范围:", style={'fontWeight': 'bold', 'marginBottom': '10px'}),
                            dcc.DatePickerRange(
                                id="date-range",
                                min_date_allowed=datetime(2024, 10, 15),
                                max_date_allowed=datetime(2025, 10, 15),
                                start_date=datetime(2024, 10, 15),
                                end_date=datetime(2025, 10, 15),
                                display_format="YYYY-MM-DD",
                            )
                        ], md=6),
                        dbc.Col([
                            html.Label("选择线路:", style={'fontWeight': 'bold', 'marginBottom': '10px'}),
                            dcc.Dropdown(
                                id="line-select",
                                options=[{"label": "总客运量", "value": "总客运量（万）"}] +
                                        [{"label": line, "value": line} for line in line_columns],
                                value="总客运量（万）",
                                clearable=False
                            )
                        ], md=6)
                    ]),
                    dcc.Graph(id="real-time-chart")
                ])
            ])
        ], width=12)
    ], className="mb-4"),

    # 第二行：客流预测模型
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(f"🔮 客流预测模型 ({model_type})",
                               style={'backgroundColor': COLORS['success'], 'color': 'white', 'fontSize': '1.1rem'}),
                dbc.CardBody([
                    dbc.Row([
                        # 左侧：预测条件设置
                        dbc.Col([
                            html.H5("预测条件设置", style={'color': COLORS['primary'], 'marginBottom': '20px'}),

                            # 模型状态显示
                            html.Div([
                                html.P("模型状态:", style={'fontWeight': 'bold', 'marginBottom': '5px'}),
                                html.Div(
                                    f"✅ {model_type}已就绪",
                                    style={
                                        'padding': '8px',
                                        'backgroundColor': COLORS['success'],
                                        'color': 'white',
                                        'borderRadius': '5px',
                                        'textAlign': 'center',
                                        'fontWeight': 'bold',
                                        'marginBottom': '15px'
                                    }
                                )
                            ]),

                            # 日期选择（只能选择未来日期）
                            dbc.Card([
                                dbc.CardHeader("📅 选择预测日期",
                                               style={'backgroundColor': COLORS['primary'], 'color': 'white',
                                                      'padding': '10px'}),
                                dbc.CardBody([
                                    dcc.DatePickerSingle(
                                        id="prediction-date",
                                        min_date_allowed=datetime(2025, 10, 16),
                                        max_date_allowed=datetime(2025, 12, 31),
                                        date=datetime(2025, 10, 16),
                                        display_format="YYYY-MM-DD",
                                        style={'width': '100%'}
                                    ),
                                    html.Div(id="weekday-display",
                                             style={'padding': '10px', 'backgroundColor': COLORS['light'],
                                                    'borderRadius': '5px', 'textAlign': 'center',
                                                    'fontWeight': 'bold', 'marginTop': '10px'})
                                ])
                            ], className="mb-3"),

                            # 线路筛选
                            dbc.Card([
                                dbc.CardHeader("🚈 预测线路选择",
                                               style={'backgroundColor': COLORS['secondary'], 'color': 'white',
                                                      'padding': '10px'}),
                                dbc.CardBody([
                                    dcc.Dropdown(
                                        id="prediction-line",
                                        options=[{"label": "总客运量预测", "value": "总客运量（万）"}] +
                                                [{"label": f"{line}预测", "value": line} for line in line_columns],
                                        value="总客运量（万）",
                                        clearable=False
                                    )
                                ])
                            ], className="mb-3"),

                            # 气象条件设置
                            dbc.Card([
                                dbc.CardHeader("🌤️ 气象条件设置",
                                               style={'backgroundColor': COLORS['warning'], 'color': 'white',
                                                      'padding': '10px'}),
                                dbc.CardBody([
                                    # 温度输入
                                    dbc.InputGroup([
                                        dbc.InputGroupText("🌡️ 预测温度"),
                                        dbc.Input(
                                            id="prediction-temp",
                                            type="number",
                                            value=25,
                                            min=-10,
                                            max=45,
                                            step=1
                                        )
                                    ], className="mb-3"),

                                    # 降水选择
                                    dbc.InputGroup([
                                        dbc.InputGroupText("💧 是否降水"),
                                        dbc.Select(
                                            id="prediction-rain",
                                            options=[
                                                {"label": "☀️ 晴天", "value": 0},
                                                {"label": "☔ 雨天", "value": 1}
                                            ],
                                            value=0
                                        )
                                    ], className="mb-3")
                                ])
                            ], className="mb-3"),

                            # 预测按钮
                            dbc.Button(
                                "🚀 开始客流预测",
                                id="prediction-btn",
                                color="danger",
                                size="lg",
                                className="w-100 mt-3",
                                style={'fontSize': '1.1rem', 'fontWeight': 'bold'}
                            )
                        ], md=4),

                        # 右侧：预测结果和图片展示
                        dbc.Col([
                            html.H5("预测结果与数据分析", style={'color': COLORS['primary'], 'marginBottom': '20px'}),

                            # 预测结果卡片
                            dbc.Card([
                                dbc.CardHeader("📊 预测结果",
                                               style={'backgroundColor': COLORS['info'], 'color': 'white',
                                                      'padding': '15px'}),
                                dbc.CardBody([
                                    html.Div(id="prediction-result", className="text-center",
                                             style={'minHeight': '150px', 'display': 'flex', 'alignItems': 'center',
                                                    'justifyContent': 'center', 'flexDirection': 'column'}),
                                ])
                            ], className="mb-4"),

                            # 分析图片展示
                            dbc.Row([
                                dbc.Col([
                                    html.H6("月度客流趋势", style={'textAlign': 'center', 'marginBottom': '10px'}),
                                    html.Img(
                                        src=f"data:image/png;base64,{image_data['monthly_trend']}",
                                        style={'width': '100%', 'borderRadius': '5px', 'border': '1px solid #ddd',
                                               'height': '150px', 'objectFit': 'cover'}
                                    )
                                ], md=6, className="mb-3"),
                                dbc.Col([
                                    html.H6("星期客流对比", style={'textAlign': 'center', 'marginBottom': '10px'}),
                                    html.Img(
                                        src=f"data:image/png;base64,{image_data['weekday_comparison']}",
                                        style={'width': '100%', 'borderRadius': '5px', 'border': '1px solid #ddd',
                                               'height': '150px', 'objectFit': 'cover'}
                                    )
                                ], md=6, className="mb-3"),
                                dbc.Col([
                                    html.H6("天气类型客流", style={'textAlign': 'center', 'marginBottom': '10px'}),
                                    html.Img(
                                        src=f"data:image/png;base64,{image_data['weather_bar']}",
                                        style={'width': '100%', 'borderRadius': '5px', 'border': '1px solid #ddd',
                                               'height': '150px', 'objectFit': 'cover'}
                                    )
                                ], md=6, className="mb-3"),
                                dbc.Col([
                                    html.H6("温度-客流关系", style={'textAlign': 'center', 'marginBottom': '10px'}),
                                    html.Img(
                                        src=f"data:image/png;base64,{image_data['temp_scatter']}",
                                        style={'width': '100%', 'borderRadius': '5px', 'border': '1px solid #ddd',
                                               'height': '150px', 'objectFit': 'cover'}
                                    )
                                ], md=6, className="mb-3"),
                                dbc.Col([
                                    html.H6("降水-工作日客流", style={'textAlign': 'center', 'marginBottom': '10px'}),
                                    html.Img(
                                        src=f"data:image/png;base64,{image_data['rain_workday']}",
                                        style={'width': '100%', 'borderRadius': '5px', 'border': '1px solid #ddd',
                                               'height': '150px', 'objectFit': 'cover'}
                                    )
                                ], md=6, className="mb-3"),
                                dbc.Col([
                                    html.H6("线路客流占比", style={'textAlign': 'center', 'marginBottom': '10px'}),
                                    html.Img(
                                        src=f"data:image/png;base64,{image_data['line_pie']}",
                                        style={'width': '100%', 'borderRadius': '5px', 'border': '1px solid #ddd',
                                               'height': '150px', 'objectFit': 'cover'}
                                    )
                                ], md=6, className="mb-3")
                            ])
                        ], md=8)
                    ])
                ])
            ])
        ], width=12)
    ])
], fluid=True, style={'backgroundColor': COLORS['background'], 'minHeight': '100vh', 'padding': '20px'})

print("✅ 应用布局构建完成")


# 回调函数：实时客流监测图表
@app.callback(
    Output("real-time-chart", "figure"),
    [Input("date-range", "start_date"),
     Input("date-range", "end_date"),
     Input("line-select", "value")]
)
def update_real_time_chart(start_date, end_date, selected_line):
    try:
        # 筛选数据
        if start_date and end_date:
            mask = (merged_df["日期"] >= start_date) & (merged_df["日期"] <= end_date)
            filtered_df = merged_df[mask]
        else:
            filtered_df = merged_df

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=filtered_df["日期"],
            y=filtered_df[selected_line],
            mode='lines',
            name=selected_line,
            line=dict(color=COLORS['primary'], width=2)
        ))

        fig.update_layout(
            title=f"{selected_line} 时间序列趋势",
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(color=COLORS['dark']),
            xaxis_title="日期",
            yaxis_title="客流量（万）",
            height=400
        )

        return fig

    except Exception as e:
        print(f"❌ 图表更新错误: {e}")
        return go.Figure()


# 回调函数：根据选择的日期自动显示星期
@app.callback(
    Output("weekday-display", "children"),
    [Input("prediction-date", "date")]
)
def update_weekday_display(selected_date):
    if selected_date:
        date_obj = datetime.strptime(selected_date, '%Y-%m-%d')
        weekday_num = date_obj.weekday()
        weekday_name = weekday_map[weekday_num]
        is_workday = "工作日" if weekday_num < 5 else "周末"

        return [
            html.Div(f"{weekday_name} ({is_workday})",
                     style={'color': COLORS['primary'], 'fontSize': '1.1rem'}),
            html.Div(f"月份: {date_obj.month}月",
                     style={'color': COLORS['secondary'], 'fontSize': '0.9rem', 'marginTop': '5px'})
        ]
    return "请选择日期"


# 回调函数：执行预测并显示结果
@app.callback(
    Output("prediction-result", "children"),
    [Input("prediction-btn", "n_clicks")],
    [State("prediction-date", "date"),
     State("prediction-line", "value"),
     State("prediction-temp", "value"),
     State("prediction-rain", "value")]
)
def execute_prediction(n_clicks, selected_date, selected_line, temperature, rain):
    if n_clicks is None:
        return [
            html.H4("等待预测...", style={'color': COLORS['secondary']}),
            html.P("请设置预测条件并点击'开始客流预测'按钮")
        ]

    try:
        date_obj = datetime.strptime(selected_date, '%Y-%m-%d')
        weekday = date_obj.weekday()
        month = date_obj.month
        is_workday = 1 if weekday < 5 else 0

        # 构造输入特征（与模型训练一致）
        X_pred = np.array([[temperature, rain, weekday, month, is_workday]])

        # ✅ 使用加载的模型预测
        y_pred = prediction_model.predict(X_pred)[0]

        # 结果展示
        return [
            html.H2("🏆 预测结果", style={'color': COLORS['success'], 'marginBottom': '15px'}),
            html.H3(f"{y_pred:.1f} 万", style={'color': COLORS['danger'], 'fontSize': '2.5rem', 'fontWeight': 'bold'}),
            html.P(f"基于 {model_type} 模型预测", style={'color': COLORS['secondary'], 'fontSize': '0.8rem'})
        ]

    except Exception as e:
        return [
            html.H4("❌ 预测出错", style={'color': COLORS['danger']}),
            html.P(str(e))
        ]

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8050, debug=False)