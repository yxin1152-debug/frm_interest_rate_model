import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import io

# --- 1. 页面配置 ---
st.set_page_config(page_title="FRM利率模型专家系统", layout="wide")

# --- 2. 高级感 UI 注入 ---
st.markdown("""
    <style>
    /* 渐变蓝色 Header */
    .gradient-text {
        background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%);
        padding: 25px;
        border-radius: 15px;
        color: white;
        text-align: center;
        font-family: 'Segoe UI', sans-serif;
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        margin-bottom: 25px;
    }
    .dev-label {
        font-size: 14px;
        letter-spacing: 2px;
        color: #00d2ff;
        font-weight: bold;
        margin-top: 10px;
    }

    /* --- 侧边栏整体背景 --- */
    [data-testid="stSidebar"] {
        background-image: linear-gradient(180deg, rgba(30, 60, 114, 0.95) 0%, rgba(14, 17, 23, 0.98) 100%);
        backdrop-filter: blur(10px);
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }

    /* 修复红框：模型控制面板标题颜色强制白 */
    [data-testid="stSidebar"] [data-testid="stSubheader"] h2,
    [data-testid="stSidebar"] [data-testid="stSubheader"] span,
    [data-testid="stSidebar"] [data-testid="stSubheader"] div p {
        color: #FFFFFF !important;
        opacity: 1 !important;
        -webkit-text-fill-color: #FFFFFF !important;
    }

    /* 修复侧边栏收起后的重新打开按钮可见性 */
    [data-testid="stSidebarCollapsedControl"] {
        color: white !important;
        background-color: rgba(30, 60, 114, 0.8) !important;
        border-radius: 0 5px 5px 0 !important;
        left: 0 !important;
        top: 10px !important;
    }

    /* 修复黄框1：下载按钮美化 */
    div.stDownloadButton > button {
        background-color: transparent !important;
        color: #FFFFFF !important;
        border: 1px solid #FFFFFF !important;
        border-radius: 8px !important;
    }
    div.stDownloadButton > button:hover {
        background-color: rgba(255, 255, 255, 0.1) !important;
        border-color: #00d2ff !important;
    }

    /* 修复黄框2：文件上传框美化 */
    [data-testid="stFileUploader"] section {
        background-color: transparent !important;
        border: 1px dashed rgba(255, 255, 255, 0.5) !important;
        border-radius: 10px !important;
    }
    [data-testid="stFileUploader"] label p {
        color: white !important;
    }

    /* 侧边栏通用文字颜色 */
    [data-testid="stSidebar"] .stMarkdown p, 
    [data-testid="stSidebar"] label {
        color: #FFFFFF !important;
    }

    /* 隐藏默认 Header 但保留控制按钮 */
    [data-testid="stHeader"] {
        background: transparent !important;
        color: white !important;
    }
    /* 隐藏顶部的装饰线 */
    [data-testid="stDecoration"] {
        display: none;
    }
    footer {visibility: hidden;}
    </style>

    <div class="gradient-text">
        <h1 style='margin:0; font-weight:800; font-size:32px;'>FRM-市场风险(Market Risk)-利率模型</h1>
        <div class="dev-label">DEVELOPER: YANG_XIN_PM</div>
    </div>
    """, unsafe_allow_html=True)


# --- 3. 模型算法封装 ---
class FRMModels:
    @staticmethod
    def get_vasicek(r0, a, b, sigma, T, dt=1 / 252):
        steps = int(T / dt)
        rates = [r0]
        for _ in range(steps):
            dr = a * (b - rates[-1]) * dt + sigma * np.sqrt(dt) * np.random.normal()
            rates.append(rates[-1] + dr)
        return rates

    @staticmethod
    def get_cir(r0, a, b, sigma, T, dt=1 / 252):
        steps = int(T / dt)
        rates = [r0]
        for _ in range(steps):
            dr = a * (b - rates[-1]) * dt + sigma * np.sqrt(max(rates[-1], 0)) * np.sqrt(dt) * np.random.normal()
            rates.append(rates[-1] + dr)
        return rates

    @staticmethod
    def get_ho_lee(r0, theta, sigma, T, dt=1 / 252):
        steps = int(T / dt)
        rates = [r0]
        for _ in range(steps):
            dr = theta * dt + sigma * np.sqrt(dt) * np.random.normal()
            rates.append(rates[-1] + dr)
        return rates


# --- 4. 侧边栏：功能实现 ---
st.sidebar.subheader("🛠️ 模型控制面板")
model_type = st.sidebar.selectbox("选择利率模型", ["Vasicek", "CIR (均值回归)", "Ho-Lee"])


def download_template(name):
    templates = {
        "Vasicek": {"r0": [0.03], "a": [0.2], "b": [0.05], "sigma": [0.02], "T": [1.0]},
        "CIR": {"r0": [0.03], "a": [0.3], "b": [0.04], "sigma": [0.03], "T": [1.0]},
        "Ho-Lee": {"r0": [0.02], "theta": [0.01], "sigma": [0.015], "T": [1.0]}
    }
    df = pd.DataFrame(templates[name.split()[0]])
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False)
    return output.getvalue()


st.sidebar.markdown("---")
st.sidebar.write("📥 **下载标准导入模板**")
st.sidebar.download_button(f"下载 {model_type.split()[0]} 模板",
                           download_template(model_type),
                           f"Template_{model_type.split()[0]}.xlsx")

st.sidebar.markdown("---")
st.sidebar.write("📂 **导入参数文件 (.xlsx, .xls, .csv)**")
uploaded_file = st.sidebar.file_uploader("", type=["xlsx", "xls", "csv"])

params = {"r0": 0.03, "a": 0.2, "b": 0.05, "sigma": 0.02, "T": 1.0, "theta": 0.01}
if uploaded_file:
    try:
        df_in = pd.read_excel(uploaded_file) if "xls" in uploaded_file.name else pd.read_csv(uploaded_file)
        params.update(df_in.iloc[0].to_dict())
        st.sidebar.success("导入成功")
    except:
        st.sidebar.error("格式错误")

st.sidebar.markdown("---")
st.sidebar.write("⚙️ **手动微调参数**")
cur_r0 = st.sidebar.number_input("初始利率 (r0)", value=float(params['r0']), format="%.4f")
cur_sigma = st.sidebar.number_input("波动率 (sigma)", value=float(params['sigma']), format="%.4f")
cur_T = st.sidebar.slider("模拟时长 (年)", 0.5, 5.0, float(params['T']), 0.5)

# --- 5. 主界面逻辑 ---
if "Vasicek" in model_type:
    path = FRMModels.get_vasicek(cur_r0, params['a'], params['b'], cur_sigma, cur_T)
    formula = r"dr_t = a(b - r_t)dt + \sigma dW_t"
    title = "Vasicek 模型路径模拟 (均值回归)"
elif "CIR" in model_type:
    path = FRMModels.get_cir(cur_r0, params['a'], params['b'], cur_sigma, cur_T)
    formula = r"dr_t = a(b - r_t)dt + \sigma\sqrt{r_t}dW_t"
    title = "CIR 模型路径模拟 (利率非负)"
else:
    path = FRMModels.get_ho_lee(cur_r0, params['theta'], cur_sigma, cur_T)
    formula = r"dr_t = \theta(t)dt + \sigma dW_t"
    title = "Ho-Lee 模型路径模拟 (无套利)"

st.subheader(title)
st.latex(formula)

fig = go.Figure()
fig.add_trace(go.Scatter(y=path, mode='lines', line=dict(color='#00d2ff', width=3),
                         fill='tozeroy', fillcolor='rgba(0, 210, 255, 0.1)'))
fig.update_layout(template="plotly_dark", xaxis_title="步数 (每日)", yaxis_title="利率 (%)",
                  yaxis=dict(tickformat=".2%"), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
st.plotly_chart(fig, use_container_width=True)

# --- 6. 数据结果展示与导出 ---
st.markdown("---")
df_res = pd.DataFrame({"Time_Step": range(len(path)), "Rate": path})
res_col1, res_col2 = st.columns([2, 1])

with res_col1:
    st.write("📊 **模拟数据预览**")
    st.dataframe(df_res.tail(10), use_container_width=True)

with res_col2:
    st.write("💾 **结果导出**")
    st.download_button("下载结果 (CSV)", df_res.to_csv(index=False).encode('utf-8'), "FRM_Result.csv")