import streamlit as st
import pandas as pd
import os
import base64
from datetime import datetime

# === 1. 系统核心配置 ===
st.set_page_config(
    page_title="探行 Tanxing - 智能全球代采",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# === 2. 核心 CSS 注入 (魔改界面，打造网站感) ===
st.markdown("""
<style>
    /* 引入谷歌字体 Inter，增加现代感 */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* --- 侧边栏：深色沉浸式设计 --- */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0F172A 0%, #1E293B 100%);
        color: white;
        border-right: 1px solid #334155;
    }
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
        color: #F8FAFC !important;
    }
    [data-testid="stSidebar"] label {
        color: #94A3B8 !important;
        font-weight: 500;
    }
    
    /* --- 主区域：高级灰背景 --- */
    .stApp {
        background-color: #F1F5F9;
    }

    /* --- 顶部导航栏 (自定义组件) --- */
    .custom-navbar {
        background: white;
        padding: 15px 30px;
        border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 25px;
    }
    .brand-text {
        font-size: 22px;
        font-weight: 800;
        background: -webkit-linear-gradient(45deg, #4F46E5, #9333EA);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .user-profile {
        display: flex;
        align-items: center;
        gap: 10px;
        color: #475569;
        font-size: 14px;
        font-weight: 600;
    }

    /* --- 商品卡片设计 (重点) --- */
    .product-card {
        background: white;
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid #E2E8F0;
        transition: all 0.3s ease;
        position: relative;
        margin-bottom: 20px;
    }
    .product-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1), 0 8px 10px -6px rgba(0, 0, 0, 0.1);
        border-color: #A5B4FC;
    }

    /* 图片区域 */
    .card-img-box {
        height: 180px;
        width: 100%;
        background: #F8FAFC;
        display: flex;
        align-items: center;
        justify-content: center;
        border-bottom: 1px solid #F1F5F9;
        position: relative;
    }
    .card-img-box img {
        width: 100%;
        height: 100%;
        object-fit: cover;
    }
    
    /* 悬浮状态标签 */
    .status-badge {
        position: absolute;
        top: 10px;
        right: 10px;
        background: rgba(15, 23, 42, 0.8);
        color: white;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 11px;
        font-weight: 600;
        backdrop-filter: blur(4px);
    }

    /* 内容区域 */
    .card-body {
        padding: 16px;
    }
    .card-title {
        font-size: 16px;
        font-weight: 700;
        color: #1E293B;
        margin-bottom: 4px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .card-platform {
        font-size: 12px;
        color: #64748B;
        background: #F1F5F9;
        padding: 2px 8px;
        border-radius: 4px;
        display: inline-block;
        margin-bottom: 12px;
    }

    /* 数据行 */
    .data-row {
        display: flex;
        justify-content: space-between;
        margin-top: 8px;
        font-size: 13px;
    }
    .label { color: #94A3B8; }
    .value { color: #334155; font-weight: 600; }
    .profit-val { font-weight: 700; font-size: 15px; }
    
    /* 利润高亮色 */
    .text-green { color: #10B981; }
    .text-red { color: #EF4444; }

    /* 输入框样式优化 */
    .stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] {
        border-radius: 8px;
        border: 1px solid #334155 !important;
        background-color: #1E293B !important;
        color: white !important;
    }
    /* 主按钮样式 */
    .stButton button {
        background: linear-gradient(90deg, #4F46E5 0%, #7C3AED 100%);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        width: 100%;
        padding: 12px 0;
        transition: opacity 0.2s;
    }
    .stButton button:hover {
        opacity: 0.9;
        transform: scale(1.02);
    }
</style>
""", unsafe_allow_html=True)

# === 3. 逻辑处理 (后端) ===
DATA_FILE = 'data_v3.csv'
IMG_DIR = 'images'
if not os.path.exists(IMG_DIR): os.makedirs(IMG_DIR)

def load_data():
    if not os.path.exists(DATA_FILE):
        df = pd.DataFrame(columns=["ID", "商品名称", "图片路径", "规格", "平台", "美元价", "汇率", "成本", "售价", "利润", "状态", "录入时间"])
        df.to_csv(DATA_FILE, index=False)
    return pd.read_csv(DATA_FILE)

def get_img_base64(path):
    if path and os.path.exists(path):
        with open(path, "rb") as f:
            return f"data:image/jpeg;base64,{base64.b64encode(f.read()).decode()}"
    return None

# === 4. 侧边栏：控制中心 ===
st.sidebar.markdown("### ⚡ 智能录入控制台")
st.sidebar.markdown("---")

with st.sidebar.form("entry_form", clear_on_submit=True):
    st.markdown("#### 📦 商品信息")
    f_img = st.file_uploader("上传商品图片", type=['jpg', 'png'])
    f_name = st.text_input("商品名称", placeholder="输入品名...")
    f_sku = st.text_input("规格/SKU", placeholder="颜色 / 尺码")
    f_platform = st.selectbox("采购平台", ["Amazon US", "Costco", "eBay", "BestBuy", "Target", "官网", "线下", "其他"])
    
    st.markdown("#### 💰 智能算价")
    col1, col2 = st.columns(2)
    with col1:
        f_rate = st.number_input("实时汇率", value=7.25, step=0.01)
    with col2:
        f_usd = st.number_input("美元进价 ($)", value=0.0)
    
    # 动态显示成本
    cny_cost = f_usd * f_rate
    st.sidebar.info(f"🇺🇸 ${f_usd} ≈ 🇨🇳 ¥{cny_cost:.2f} (成本)")
    
    f_sell = st.number_input("客户售价 (¥)", value=0.0)
    
    f_status = st.selectbox("初始状态", ["待采购", "已下单", "运输中", "已入库"])
    
    btn_submit = st.form_submit_button("🚀 立即录入系统")

    if btn_submit and f_name:
        img_path = ""
        if f_img:
            ts = datetime.now().strftime("%Y%m%d%H%M%S")
            img_path = os.path.join(IMG_DIR, f"{ts}.jpg")
            with open(img_path, "wb") as f: f.write(f_img.getbuffer())
        
        profit = f_sell - cny_cost
        new_data = {
            "ID": datetime.now().strftime("%f"),
            "商品名称": f_name, "图片路径": img_path, "规格": f_sku, "平台": f_platform,
            "美元价": f_usd, "汇率": f_rate, "成本": round(cny_cost, 2), "售价": f_sell,
            "利润": round(profit, 2), "状态": f_status, "录入时间": datetime.now().strftime("%Y-%m-%d")
        }
        df = load_data()
        df = pd.concat([pd.DataFrame([new_data]), df], ignore_index=True)
        df.to_csv(DATA_FILE, index=False)
        st.toast(f"✅ 已成功添加：{f_name}")

# === 5. 主界面：网站式布局 ===

# 顶部导航条 (HTML)
st.markdown("""
<div class="custom-navbar">
    <div class="brand-text">⚡ Tanxing 探行智能</div>
    <div class="user-profile">
        <span>📅 Today: {}</span>
        <span style="background:#EFF6FF; color:#4F46E5; padding:5px 10px; border-radius:6px; font-weight:700">Admin</span>
    </div>
</div>
""".format(datetime.now().strftime("%Y-%m-%d")), unsafe_allow_html=True)

# 数据读取
df = load_data()

# 顶部数据概览 (Metrics)
if not df.empty:
    tot_profit = df['利润'].sum()
    tot_count = len(df)
    pending = len(df[df['状态'].isin(['待采购', '已下单'])])
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("📦 总代采单量", tot_count, delta="订单总数")
    m2.metric("💰 累计净利润", f"¥{tot_profit:,.0f}", delta="本月累计")
    m3.metric("🔥 待处理任务", pending, delta="需要关注", delta_color="inverse")
    m4.metric("📈 平均利润率", f"{(tot_profit/df['售价'].sum()*100) if df['售价'].sum()>0 else 0:.1f}%")

st.markdown("---")

# 筛选区
c_filter, c_search = st.columns([1, 3])
with c_filter:
    filter_status = st.multiselect("状态筛选", df['状态'].unique() if not df.empty else [])
with c_search:
    search_txt = st.text_input("快速搜索", placeholder="搜索商品名称、规格或平台...")

# 数据过滤逻辑
view_df = df
if filter_status:
    view_df = view_df[view_df['状态'].isin(filter_status)]
if search_txt:
    view_df = view_df[view_df['商品名称'].str.contains(search_txt, case=False)]

# === 6. 核心展示：Grid 网格系统 ===
if view_df.empty:
    st.info("👋 暂无数据，请在左侧深色侧边栏进行录入。")
else:
    # 自定义 Grid 布局 (3列)
    cols = st.columns(3)
    
    # 倒序遍历显示
    for i, (idx, row) in enumerate(view_df[::-1].iterrows()):
        with cols[i % 3]:
            # 图片处理
            b64_img = get_img_base64(row['图片路径'])
            img_tag = f'<img src="{b64_img}">' if b64_img else '<div style="height:100%; display:flex; align-items:center; justify-content:center; color:#CBD5E1; background:#F1F5F9">暂无图片</div>'
            
            # 利润颜色
            profit_cls = "text-green" if row['利润'] > 0 else "text-red"
            profit_icon = "↗" if row['利润'] > 0 else "↘"
            
            # 卡片 HTML 渲染
            st.markdown(f"""
            <div class="product-card">
                <div class="card-img-box">
                    {img_tag}
                    <div class="status-badge">{row['状态']}</div>
                </div>
                <div class="card-body">
                    <div class="card-platform">{row['平台']}</div>
                    <div class="card-title" title="{row['商品名称']}">{row['商品名称']}</div>
                    <div style="font-size:12px; color:#94A3B8; margin-bottom:10px">{row['规格']}</div>
                    
                    <div style="border-top:1px dashed #E2E8F0; margin:10px 0;"></div>
                    
                    <div class="data-row">
                        <span class="label">进价</span>
                        <span class="value">${row['美元价']}</span>
                    </div>
                    <div class="data-row">
                        <span class="label">售价</span>
                        <span class="value">¥{row['售价']}</span>
                    </div>
                    <div class="data-row" style="margin-top:12px; align-items:center">
                        <span class="label">预估利润</span>
                        <span class="profit-val {profit_cls}">{profit_icon} ¥{row['利润']}</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # 卡片下的操作按钮（Streamlit限制，按钮只能在HTML外）
            if st.button(f"查看详情 #{idx}", key=f"btn_{idx}"):
                st.toast(f"正在打开 {row['商品名称']} 的物流详情...")