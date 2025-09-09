import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import io
import datetime
import warnings
from fpdf import FPDF
import tempfile
import base64
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
from sklearn.pipeline import Pipeline
import concurrent.futures
import time
import re
warnings.filterwarnings('ignore')

# 导入报告生成相关库
import sys
import subprocess
from reportlab.lib.pagesizes import letter, A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.units import inch, cm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import os
import json
import zipfile
import chardet

# 设置中文字体支持
try:
    # 尝试使用系统自带的中文字体
    chinese_fonts = ['SimHei', 'SimSun', 'KaiTi', 'Microsoft YaHei', 'STSong']
    available_fonts = []
    
    for font in chinese_fonts:
        try:
            # 尝试注册字体
            font_path = fm.findfont(fm.FontProperties(family=font))
            pdfmetrics.registerFont(TTFont(font, font_path))
            available_fonts.append(font)
        except:
            continue
    
    if available_fonts:
        # 使用第一个可用的中文字体
        chinese_font_name = available_fonts[0]
        has_chinese_font = True
    else:
        # 如果系统没有中文字体，尝试使用内置字体
        try:
            # 检查当前目录下的fonts文件夹
            font_dir = os.path.join(os.path.dirname(__file__), 'fonts')
            if os.path.exists(font_dir):
                font_files = [f for f in os.listdir(font_dir) if f.endswith('.ttf') or f.endswith('.ttc')]
                if font_files:
                    font_path = os.path.join(font_dir, font_files[0])
                    pdfmetrics.registerFont(TTFont('ChineseFont', font_path))
                    chinese_font_name = 'ChineseFont'
                    has_chinese_font = True
                else:
                    has_chinese_font = False
            else:
                has_chinese_font = False
        except Exception as e:
            has_chinese_font = False
except Exception as e:
    has_chinese_font = False

# 设置页面
st.set_page_config(
    page_title="AEM电解槽测试数据分析平台",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 注入自定义CSS
def inject_custom_css():
    st.markdown("""
    <style>
    /* 全局样式 */
    .stApp {
        background: linear-gradient(to right bottom, #0f2027, #203a43, #2c5364);
        color: #ffffff;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    
    /* 标题样式 */
    h1, h2, h3, h4, h5, h6 {
        color: #00ffff !important;
        text-shadow: 0 0 10px rgba(0, 255, 255, 0.5);
        font-weight: bold;
    }
    
    /* 侧边栏样式 */
    section[data-testid="stSidebar"] {
        background: rgba(10, 25, 47, 0.8) !important;
        backdrop-filter: blur(10px);
        border-right: 1px solid rgba(0, 255, 255, 0.2);
    }
    
    /* 按钮样式 */
    .stButton>button {
        background: linear-gradient(135deg, #6e8efb, #a777e3);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.5rem 1rem;
        box-shadow: 0 0 10px rgba(167, 119, 227, 0.5);
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        box-shadow: 0 0 15px rgba(167, 119, 227, 0.8);
        background: linear-gradient(135deg, #a777e3, #6e8efb);
        transform: translateY(-2px);
    }
    
    /* 输入框和选择框标签 */
    .stTextInput label, .stSelectbox label, .stSlider label, .stMultiselect label {
        font-weight: bold;
        color: #00ffff !important;
        text-shadow: 0 0 5px rgba(0, 255, 255, 0.5);
    }
    
    /* 数据框样式 */
    .stDataFrame {
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 5px;
        background-color: rgba(28, 43, 65, 0.5);
    }
    
    /* 表格行交替颜色 */
    .stDataFrame tbody tr:nth-child(even) {
        background-color: rgba(0, 240, 255, 0.05) !important;
    }
    
    /* 指标卡片样式 */
    div[data-testid="stMetric"] {
        background-color: rgba(28, 43, 65, 0.5);
        border: 1px solid rgba(0, 240, 255, 0.3);
        padding: 10px;
        border-radius: 10px;
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
    }
    
    div[data-testid="stMetricLabel"] {
        color: #a0a0a0;
    }
    
    div[data-testid="stMetricValue"] {
        color: #00ffff;
        font-weight: bold;
    }
    
    /* 选项卡样式 */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: rgba(28, 43, 65, 0.5);
        border-radius: 8px 8px 0 0;
        padding: 10px 16px;
        border: 1px solid rgba(0, 240, 255, 0.3);
    }
    
    .stTabs [aria-selected="true"] {
        background-color: rgba(0, 240, 255, 0.2);
        border-bottom: 2px solid #00ffff;
    }
    
    /* 进度条样式 */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #6e8efb, #a777e3);
    }
    
    /* 成功消息样式 */
    .stSuccess {
        background-color: rgba(0, 200, 83, 0.2);
        border: 1px solid rgba(0, 200, 83, 0.5);
        border-radius: 5px;
    }
    
    /* 警告消息样式 */
    .stWarning {
        background-color: rgba(255, 193, 7, 0.2);
        border: 1px solid rgba(255, 193, 7, 0.5);
        border-radius: 5px;
    }
    
    /* 错误消息样式 */
    .stError {
        background-color: rgba(255, 87, 34, 0.2);
        border: 1px solid rgba(255, 87, 34, 0.5);
        border-radius: 5px;
    }
    
    /* 信息消息样式 */
    .stInfo {
        background-color: rgba(3, 169, 244, 0.2);
        border: 1px solid rgba(3, 169, 244, 0.5);
        border-radius: 5px;
    }
    
    /* 扩展器样式 */
    .streamlit-expanderHeader {
        background-color: rgba(28, 43, 65, 0.5);
        border: 1px solid rgba(0, 240, 255, 0.3);
        border-radius: 5px;
        padding: 10px;
        margin-bottom: 5px;
    }
    
    .streamlit-expanderContent {
        background-color: rgba(28, 43, 65, 0.3);
        border: 1px solid rgba(0, 240, 255, 0.2);
        border-radius: 0 0 5px 5px;
        padding: 10px;
    }
    
    /* 滑块样式 */
    .stSlider .st-ae {
        color: #00ffff;
    }
    
    /* 数字输入框样式 */
    .stNumberInput input {
        background-color: rgba(28, 43, 65, 0.5);
        color: white;
        border: 1px solid rgba(0, 240, 255, 0.3);
    }
    
    /* 文件上传器样式 */
    .stFileUploader {
        border: 1px dashed rgba(0, 240, 255, 0.5);
        border-radius: 5px;
        padding: 10px;
    }
    </style>
    """, unsafe_allow_html=True)

# 应用标题和说明
inject_custom_css()

st.title("⚡ AEM电解槽测试数据分析平台")
st.markdown("""
<div style="background: linear-gradient(135deg, rgba(110, 142, 251, 0.2), rgba(167, 119, 227, 0.2)); 
            padding: 20px; border-radius: 10px; border-left: 4px solid #6e8efb;">
本应用用于上传、分析和可视化50kW AEM电解槽测试数据。
支持静态性能测试、动态响应测试、长时间运行测试等多种测试类型的数据分析。
</div>
""", unsafe_allow_html=True)

# 侧边栏 - 文件上传和配置
with st.sidebar:
    st.header("📤 数据上传")
    uploaded_file = st.file_uploader("选择CSV数据文件", type=["csv"])
    
    # 示例数据
    if st.button("🚀 使用示例数据", use_container_width=True):
        # 创建示例数据
        np.random.seed(42)
        time_index = pd.date_range(start="2023-01-01", periods=1000, freq="min")
        example_data = {
            "Timestamp": time_index,
            "Current_A": np.random.normal(500, 50, 1000),
            "Voltage_V": np.random.normal(2.0, 0.1, 1000),
            "Power_kW": np.random.normal(1.0, 0.1, 1000),
            "H2_FlowRate_Nm3h": np.random.normal(0.2, 0.02, 1000),
            "O2_FlowRate_Nm3h": np.random.normal(0.1, 0.01, 1000),
            "Temp_Inlet_C": np.random.normal(60, 5, 1000),
            "Temp_Outlet_C": np.random.normal(65, 5, 1000),
            "H2_Pressure_bar": np.random.normal(30, 1, 1000),
            "O2_Pressure_bar": np.random.normal(30.2, 1, 1000),
            "H2_Purity_percent": np.random.normal(99.9, 0.05, 1000),
            "O2_Purity_percent": np.random.normal(99.5, 0.1, 1000),
            "H2_in_O2_ppm": np.random.normal(500, 100, 1000),
            "Efficiency_percent": np.random.normal(75, 2, 1000)
        }
        example_df = pd.DataFrame(example_data)
        # 保存为CSV供下载
        csv = example_df.to_csv(index=False)
        st.download_button(
            label="📥 下载示例数据",
            data=csv,
            file_name="aem_example_data.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    st.header("⚙️ 分析设置")
    test_type = st.selectbox(
        "选择测试类型",
        ["静态性能测试", "动态响应测试", "长时间运行测试", "启动与边界测试", "安全测试"]
    )
    
    time_column_options = st.multiselect(
        "选择可能的时间列",
        ["Timestamp", "Time", "日期时间", "时间戳", "Date", "DateTime"],
        default=["Timestamp", "Time"]
    )
    
    st.header("🔧 数据预处理")
    missing_data_handling = st.selectbox(
        "缺失值处理方式",
        ["不处理", "删除缺失行", "向前填充", "向后填充", "均值填充", "中位数填充"]
    )
    
    # 数据过滤选项
    st.subheader("数据过滤")
    filter_enabled = st.checkbox("启用数据过滤")
    if filter_enabled:
        filter_column = st.selectbox("选择过滤列", ["请选择"] + st.session_state.get('available_columns', []))
        if filter_column != "请选择":
            min_val = st.number_input("最小值", value=float(st.session_state.get('df', pd.DataFrame()).get(filter_column, pd.Series()).min() if not st.session_state.get('df', pd.DataFrame()).empty else 0.0))
            max_val = st.number_input("最大值", value=float(st.session_state.get('df', pd.DataFrame()).get(filter_column, pd.Series()).max() if not st.session_state.get('df', pd.DataFrame()).empty else 100.0))
    
    st.header("📊 可视化选项")
    theme = st.selectbox("选择图表主题", ["plotly_dark", "plotly", "plotly_white", "ggplot2", "seaborn"])
    chart_height = st.slider("图表高度", 400, 800, 500)
    
    # 添加编码选择器
    encoding_type = st.selectbox(
        "选择文件编码",
        ["自动检测", "utf-8", "gbk", "gb2312", "latin-1", "big5", "utf-8-sig", "cp936"]
    )
    
    # 添加分隔符选择
    delimiter_type = st.selectbox(
        "选择分隔符",
        ["自动检测", "逗号", "分号", "制表符", "空格"]
    )
    
    # 添加日期格式选择
    date_format = st.text_input("日期时间格式 (可选)", value="自动检测")

# 数据处理函数
@st.cache_data
def load_data(uploaded_file, encoding_type="自动检测", missing_data_handling="不处理", 
              delimiter_type="自动检测", date_format="自动检测", time_column_options=None):
    """加载和预处理数据"""
    if uploaded_file is not None:
        try:
            # 读取文件前几行来检测编码和分隔符
            file_content = uploaded_file.read()
            uploaded_file.seek(0)
            
            # 自动检测编码
            if encoding_type == "自动检测":
                detected_encoding = chardet.detect(file_content)['encoding']
                if detected_encoding:
                    encoding_type = detected_encoding
                    st.info(f"检测到编码: {encoding_type}")
                else:
                    encoding_type = 'utf-8'  # 默认编码
            
            # 自动检测分隔符
            delimiter_map = {
                "逗号": ",",
                "分号": ";",
                "制表符": "\t",
                "空格": " "
            }
            
            if delimiter_type == "自动检测":
                # 尝试常见分隔符
                for delim in [",", ";", "\t", " "]:
                    try:
                        uploaded_file.seek(0)
                        pd.read_csv(uploaded_file, encoding=encoding_type, sep=delim, nrows=5)
                        delimiter = delim
                        st.info(f"检测到分隔符: {repr(delim)}")
                        break
                    except:
                        continue
                else:
                    delimiter = ","  # 默认分隔符
            else:
                delimiter = delimiter_map.get(delimiter_type, ",")
            
            # 读取数据
            uploaded_file.seek(0)
            df = pd.read_csv(uploaded_file, encoding=encoding_type, sep=delimiter)
            
            # 删除全为空值的行
            df = df.dropna(how='all')
            
            # 清理列名：去除空格和特殊字符
            df.columns = [col.strip().replace(' ', '_').replace('/', '_').replace('(', '').replace(')', '') 
                         for col in df.columns]
            
            # 尝试自动识别时间列
            time_cols = []
            if time_column_options:
                time_cols = [col for col in time_column_options if col in df.columns]
            
            # 如果没有找到指定的时间列，尝试自动检测
            if not time_cols:
                time_patterns = [
                    r'.*[Tt]ime.*', r'.*[Dd]ate.*', r'.*timestamp.*', 
                    r'.*日期.*', r'.*时间.*'
                ]
                for pattern in time_patterns:
                    time_cols = [col for col in df.columns if re.match(pattern, col, re.IGNORECASE)]
                    if time_cols:
                        break
            
            # 处理时间列
            if time_cols:
                time_col = time_cols[0]  # 使用第一个找到的时间列
                st.info(f"使用时间列: {time_col}")
                
                # 尝试多种日期格式
                date_formats = [
                    "%Y/%m/%d %H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M",
                    "%Y/%m/%d %H:%M:%S", "%d/%m/%Y %H:%M", "%m/%d/%Y %H:%M",
                    "%Y%m%d %H%M%S", "%Y%m%d%H%M%S", "%Y-%m-%d", "%Y/%m/%d",
                    "%d-%m-%Y", "%m-%d-%Y", "%d/%m/%Y", "%m/%d/%Y"
                ]
                
                if date_format != "自动检测":
                    date_formats = [date_format] + date_formats
                
                for fmt in date_formats:
                    try:
                        df[time_col] = pd.to_datetime(df[time_col], format=fmt)
                        st.success(f"成功解析时间格式: {fmt}")
                        break
                    except:
                        continue
                else:
                    # 如果所有格式都失败，尝试自动解析
                    try:
                        df[time_col] = pd.to_datetime(df[time_col], errors='coerce')
                        st.warning("时间列自动解析，可能存在错误")
                    except:
                        st.error("时间列解析失败")
                
                # 重命名时间列为Timestamp以便后续使用
                df = df.rename(columns={time_col: "Timestamp"})
                df = df.sort_values(by="Timestamp")
            
            # 处理缺失值
            if missing_data_handling != "不处理":
                if missing_data_handling == "删除缺失行":
                    df = df.dropna()
                elif missing_data_handling == "向前填充":
                    df = df.fillna(method='ffill')
                elif missing_data_handling == "向后填充":
                    df = df.fillna(method='bfill')
                elif missing_data_handling == "均值填充":
                    numeric_cols = df.select_dtypes(include=[np.number]).columns
                    for col in numeric_cols:
                        df[col] = df[col].fillna(df[col].mean())
                elif missing_data_handling == "中位数填充":
                    numeric_cols = df.select_dtypes(include=[np.number]).columns
                    for col in numeric_cols:
                        df[col] = df[col].fillna(df[col].median())
            
            # 显示数据基本信息
            st.success(f"数据加载成功! 数据集形状: {df.shape[0]}行 × {df.shape[1]}列")
            
            # 存储可用列到session state
            st.session_state.available_columns = df.columns.tolist()
            
            # 显示数据前几行
            with st.expander("查看数据前10行"):
                st.dataframe(df.head(10))
                
            # 显示数据统计信息
            with st.expander("查看数据统计信息"):
                st.dataframe(df.describe())
                
            # 显示列信息
            with st.expander("查看列信息"):
                col_info = pd.DataFrame({
                    '列名': df.columns,
                    '数据类型': df.dtypes.values,
                    '非空值数量': df.count().values,
                    '缺失值数量': df.isnull().sum().values
                })
                st.dataframe(col_info)
                
            return df
        except Exception as e:
            st.error(f"数据加载错误: {str(e)}")
            return None
    else:
        st.info("请上传CSV文件以开始分析")
        return None

# 数据质量检查函数
def check_data_quality(df):
    """检查数据质量"""
    st.subheader("📊 数据质量检查")
    
    # 检查缺失值
    missing_values = df.isnull().sum()
    if missing_values.sum() > 0:
        st.warning(f"数据中存在缺失值: {missing_values[missing_values > 0].to_dict()}")
    else:
        st.success("数据完整，无缺失值")
    
    # 检查重复值
    duplicates = df.duplicated().sum()
    if duplicates > 0:
        st.warning(f"数据中存在 {duplicates} 个重复行")
    else:
        st.success("数据无重复行")
    
    # 检查异常值（基于标准差）
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    outlier_info = {}
    for col in numeric_cols:
        if df[col].count() > 0:  # 确保列有数据
            col_mean = df[col].mean()
            col_std = df[col].std()
            if col_std > 0:  # 避免除零错误
                outliers = df[(df[col] < col_mean - 3*col_std) | (df[col] > col_mean + 3*col_std)]
                if len(outliers) > 0:
                    outlier_info[col] = len(outliers)
    
    if outlier_info:
        st.warning(f"检测到可能异常值: {outlier_info}")
    else:
        st.success("未检测到明显异常值")

# 高级可视化函数
def create_advanced_visualizations(df, theme, height):
    """创建高级分析可视化"""
    st.header("🔬 高级分析")
    
    # 创建选项卡
    tab1, tab2, tab3 = st.tabs(["效率分析", "相关性分析", "自定义分析"])
    
    with tab1:
        # 系统效率分析
        efficiency_cols = [col for col in df.columns if 'efficiency' in col.lower() or '效率' in col.lower()]
        current_cols = [col for col in df.columns if 'current' in col.lower() or '电流' in col.lower()]
        
        if efficiency_cols and current_cols and "Timestamp" in df.columns:
            eff_col = efficiency_cols[0]
            curr_col = current_cols[0]
            
            # 确保数据中没有NaN值
            valid_data = df[[curr_col, eff_col]].dropna()
            
            if len(valid_data) > 0:
                fig = px.scatter(valid_data, x=curr_col, y=eff_col, 
                                color=eff_col, size=curr_col,
                                title=f"{curr_col}-{eff_col}关系图", 
                                template=theme, height=height,
                                labels={curr_col: f"{curr_col} (A)", eff_col: f"{eff_col} (%)"})
                st.plotly_chart(fig, use_container_width=True)
                
                # 效率分布直方图
                fig_hist = px.histogram(valid_data, x=eff_col, 
                                       title=f"{eff_col}分布", 
                                       template=theme, height=height,
                                       labels={eff_col: f"{eff_col} (%)"})
                st.plotly_chart(fig_hist, use_container_width=True)
            else:
                st.info("效率或电流数据列中没有有效数据")
        else:
            st.info("缺少效率或电流数据列")
    
    with tab2:
        # 相关性热力图
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 1:
            # 删除包含NaN的行
            numeric_df = df[numeric_cols].dropna()
            if len(numeric_df) > 0:
                corr_matrix = numeric_df.corr()
                fig_corr = px.imshow(corr_matrix, 
                                    title="参数相关性热力图",
                                    aspect="auto",
                                    template=theme, height=height)
                st.plotly_chart(fig_corr, use_container_width=True)
                
                # 散点矩阵图
                if len(numeric_cols) > 3:
                    selected_cols = st.multiselect("选择参数进行散点矩阵分析", 
                                                  numeric_cols.tolist(), 
                                                  default=numeric_cols[:4].tolist())
                    if len(selected_cols) >= 2:
                        # 确保选择的列中没有NaN值
                        scatter_data = df[selected_cols].dropna()
                        if len(scatter_data) > 0:
                            fig_matrix = px.scatter_matrix(scatter_data, dimensions=selected_cols,
                                                          title="参数散点矩阵图",
                                                          template=theme, height=height)
                            st.plotly_chart(fig_matrix, use_container_width=True)
                        else:
                            st.warning("选择的参数中没有有效数据")
            else:
                st.warning("数值型数据中没有有效数据")
    
    with tab3:
        # 自定义分析功能
        st.subheader("自定义分析")
        x_axis = st.selectbox("选择X轴参数", df.columns.tolist())
        y_axis = st.selectbox("选择Y轴参数", df.columns.tolist())
        
        if st.button("生成自定义图表"):
            # 确保选择的列是数值型
            if df[x_axis].dtype in [np.int64, np.float64] and df[y_axis].dtype in [np.int64, np.float64]:
                # 删除NaN值
                valid_data = df[[x_axis, y_axis]].dropna()
                
                if len(valid_data) > 0:
                    # 获取单位标签
                    x_label = f"{x_axis} (单位)"
                    y_label = f"{y_axis} (单位)"
                    
                    # 根据常见参数名猜测单位
                    if 'current' in x_axis.lower() or '电流' in x_axis.lower():
                        x_label = f"{x_axis} (A)"
                    elif 'voltage' in x_axis.lower() or '电压' in x_axis.lower():
                        x_label = f"{x_axis} (V)"
                    elif 'power' in x_axis.lower() or '功率' in x_axis.lower():
                        x_label = f"{x_axis} (kW)"
                    elif 'pressure' in x_axis.lower() or '压力' in x_axis.lower():
                        x_label = f"{x_axis} (bar)"
                    elif 'temp' in x_axis.lower() or '温度' in x_axis.lower():
                        x_label = f"{x_axis} (°C)"
                    elif 'flow' in x_axis.lower() or '流量' in x_axis.lower():
                        x_label = f"{x_axis} (Nm³/h)"
                    elif 'purity' in x_axis.lower() or '纯度' in x_axis.lower():
                        x_label = f"{x_axis} (%)"
                    elif 'efficiency' in x_axis.lower() or '效率' in x_axis.lower():
                        x_label = f"{x_axis} (%)"
                    elif 'ppm' in x_axis.lower():
                        x_label = f"{x_axis} (ppm)"
                    
                    if 'current' in y_axis.lower() or '电流' in y_axis.lower():
                        y_label = f"{y_axis} (A)"
                    elif 'voltage' in y_axis.lower() or '电压' in y_axis.lower():
                        y_label = f"{y_axis} (V)"
                    elif 'power' in y_axis.lower() or '功率' in y_axis.lower():
                        y_label = f"{y_axis} (kW)"
                    elif 'pressure' in y_axis.lower() or '压力' in y_axis.lower():
                        y_label = f"{y_axis} (bar)"
                    elif 'temp' in y_axis.lower() or '温度' in y_axis.lower():
                        y_label = f"{y_axis} (°C)"
                    elif 'flow' in y_axis.lower() or '流量' in y_axis.lower():
                        y_label = f"{y_axis} (Nm³/h)"
                    elif 'purity' in y_axis.lower() or '纯度' in y_axis.lower():
                        y_label = f"{y_axis} (%)"
                    elif 'efficiency' in y_axis.lower() or '效率' in y_axis.lower():
                        y_label = f"{y_axis} (%)"
                    elif 'ppm' in y_axis.lower():
                        y_label = f"{y_axis} (ppm)"
                    
                    fig_custom = px.scatter(valid_data, x=x_axis, y=y_axis, 
                                          title=f"{y_axis} vs {x_axis}",
                                          template=theme, height=height,
                                          labels={x_axis: x_label, y_axis: y_label})
                    
                    # 添加趋势线
                    if len(valid_data) > 10:  # 只有足够的数据点才添加趋势线
                        try:
                            # 多项式回归
                            x_vals = valid_data[x_axis].values.reshape(-1, 1)
                            y_vals = valid_data[y_axis].values
                            
                            # 创建多项式特征
                            degree = st.slider("多项式阶数", 1, 4, 2)
                            model = Pipeline([('poly', PolynomialFeatures(degree=degree)),
                                             ('linear', LinearRegression())])
                            model.fit(x_vals, y_vals)
                            
                            # 生成预测点
                            x_range = np.linspace(x_vals.min(), x_vals.max(), 100).reshape(-1, 1)
                            y_pred = model.predict(x_range)
                            
                            # 添加趋势线到图表
                            fig_custom.add_trace(go.Scatter(x=x_range.flatten(), y=y_pred, 
                                                           name=f'{degree}阶多项式趋势线',
                                                           line=dict(color='red', width=2)))
                        except Exception as e:
                            st.warning(f"无法计算趋势线: {str(e)}")
                    
                    st.plotly_chart(fig_custom, use_container_width=True)
                else:
                    st.warning("选择的参数中没有有效数据")
            else:
                st.warning("请选择数值型参数进行分析")

# 可视化函数
def create_static_test_visualizations(df, theme, height):
    """创建静态性能测试可视化"""
    st.header("📈 静态性能测试分析")
    
    # 创建选项卡
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["电压电流特性", "气体生产分析", "温度压力分析", "纯度分析", "高级分析"])
    
    with tab1:
        # 电压-电流曲线
        voltage_cols = [col for col in df.columns if 'voltage' in col.lower() or '电压' in col.lower()]
        current_cols = [col for col in df.columns if 'current' in col.lower() or '电流' in col.lower()]
        
        if voltage_cols and current_cols:
            volt_col = voltage_cols[0]
            curr_col = current_cols[0]
            
            # 删除NaN值
            valid_data = df[[curr_col, volt_col]].dropna()
            
            if len(valid_data) > 0:
                fig1 = px.scatter(valid_data, x=curr_col, y=volt_col, 
                                 title="电压-电流特性曲线",
                                 template=theme, height=height,
                                 labels={curr_col: f"{curr_col} (A)", volt_col: f"{volt_col} (V)"})
                st.plotly_chart(fig1, use_container_width=True)
            else:
                st.warning("电压或电流数据中没有有效数据")
        
        # 电压时间变化分析
        if voltage_cols and "Timestamp" in df.columns:
            volt_col = voltage_cols[0]
            valid_data = df[["Timestamp", volt_col]].dropna()
            
            if len(valid_data) > 0:
                fig_voltage_time = px.line(valid_data, x="Timestamp", y=volt_col,
                                         title="电压随时间变化",
                                         template=theme, height=height,
                                         labels={"Timestamp": "时间", volt_col: f"{volt_col} (V)"})
                st.plotly_chart(fig_voltage_time, use_container_width=True)
            else:
                st.warning("电压或时间数据中没有有效数据")
        
        # 电流时间变化分析
        if current_cols and "Timestamp" in df.columns:
            curr_col = current_cols[0]
            valid_data = df[["Timestamp", curr_col]].dropna()
            
            if len(valid_data) > 0:
                fig_current_time = px.line(valid_data, x="Timestamp", y=curr_col,
                                         title="电流随时间变化",
                                         template=theme, height=height,
                                         labels={"Timestamp": "时间", curr_col: f"{curr_col} (A)"})
                st.plotly_chart(fig_current_time, use_container_width=True)
            else:
                st.warning("电流或时间数据中没有有效数据")
        
        # 功率曲线
        power_cols = [col for col in df.columns if 'power' in col.lower() or '功率' in col.lower()]
        if power_cols and "Timestamp" in df.columns:
            power_col = power_cols[0]
            valid_data = df[["Timestamp", power_col]].dropna()
            
            if len(valid_data) > 0:
                fig2 = px.line(valid_data, x="Timestamp", y=power_col,
                              title="功率随时间变化",
                              template=theme, height=height,
                              labels={"Timestamp": "时间", power_col: f"{power_col} (kW)"})
                st.plotly_chart(fig2, use_container_width=True)
            else:
                st.warning("功率或时间数据中没有有效数据")
    
    with tab2:
        # 氢气氧气流量
        h2_flow_cols = [col for col in df.columns if 'h2' in col.lower() and 'flow' in col.lower()]
        o2_flow_cols = [col for col in df.columns if 'o2' in col.lower() and 'flow' in col.lower()]
        
        if h2_flow_cols and o2_flow_cols and "Timestamp" in df.columns:
            h2_flow_col = h2_flow_cols[0]
            o2_flow_col = o2_flow_cols[0]
            
            valid_data = df[["Timestamp", h2_flow_col, o2_flow_col]].dropna()
            
            if len(valid_data) > 0:
                fig = make_subplots(specs=[[{"secondary_y": False}]])
                fig.add_trace(go.Scatter(x=valid_data["Timestamp"], y=valid_data[h2_flow_col], 
                                        name="氢气流量", line=dict(color='blue')))
                fig.add_trace(go.Scatter(x=valid_data["Timestamp"], y=valid_data[o2_flow_col], 
                                        name="氧气流量", line=dict(color='red')))
                fig.update_layout(title="氢气氧气流量随时间变化",
                                 template=theme, height=height,
                                 xaxis_title="时间",
                                 yaxis_title="流量 (Nm³/h)")
                st.plotly_chart(fig, use_container_width=True)
                
                # 气体生产统计
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("平均氢气流量", f"{valid_data[h2_flow_col].mean():.3f} Nm³/h")
                col2.metric("平均氧气流量", f"{valid_data[o2_flow_col].mean():.3f} Nm³/h")
                col3.metric("最大氢气流量", f"{valid_data[h2_flow_col].max():.3f} Nm³/h")
                col4.metric("最大氧气流量", f"{valid_data[o2_flow_col].max():.3f} Nm³/h")
            else:
                st.warning("气体流量或时间数据中没有有效数据")
    
    with tab3:
        # 温度压力分析
        temp_in_cols = [col for col in df.columns if 'temp' in col.lower() and 'in' in col.lower()]
        temp_out_cols = [col for col in df.columns if 'temp' in col.lower() and 'out' in col.lower()]
        h2_pressure_cols = [col for col in df.columns if 'h2' in col.lower() and 'pressure' in col.lower()]
        o2_pressure_cols = [col for col in df.columns if 'o2' in col.lower() and 'pressure' in col.lower()]
        
        if temp_in_cols and temp_out_cols and "Timestamp" in df.columns:
            temp_in_col = temp_in_cols[0]
            temp_out_col = temp_out_cols[0]
            
            valid_data = df[["Timestamp", temp_in_col, temp_out_col]].dropna()
            
            if len(valid_data) > 0:
                fig = make_subplots(rows=2, cols=1, subplot_titles=("温度变化", "压力变化"))
                
                # 温度
                fig.add_trace(go.Scatter(x=valid_data["Timestamp"], y=valid_data[temp_in_col], 
                                        name="进口温度"), row=1, col=1)
                fig.add_trace(go.Scatter(x=valid_data["Timestamp"], y=valid_data[temp_out_col], 
                                        name="出口温度"), row=1, col=1)
                
                # 压力
                if h2_pressure_cols and o2_pressure_cols and "Timestamp" in df.columns:
                    h2_press_col = h2_pressure_cols[0]
                    o2_press_col = o2_pressure_cols[0]
                    
                    pressure_data = df[["Timestamp", h2_press_col, o2_press_col]].dropna()
                    
                    if len(pressure_data) > 0:
                        fig.add_trace(go.Scatter(x=pressure_data["Timestamp"], y=pressure_data[h2_press_col], 
                                                name="氢气压力"), row=2, col=1)
                        fig.add_trace(go.Scatter(x=pressure_data["Timestamp"], y=pressure_data[o2_press_col], 
                                                name="氧气压力"), row=2, col=1)
                
                fig.update_layout(height=height*1.5, template=theme,
                                 xaxis_title="时间", xaxis2_title="时间",
                                 yaxis_title="温度 (°C)", yaxis2_title="压力 (bar)")
                st.plotly_chart(fig, use_container_width=True)
                
                # 氢氧压力差分析
                if h2_pressure_cols and o2_pressure_cols and "Timestamp" in df.columns:
                    h2_press_col = h2_pressure_cols[0]
                    o2_press_col = o2_pressure_cols[0]
                    
                    pressure_data = df[["Timestamp", h2_press_col, o2_press_col]].dropna()
                    
                    if len(pressure_data) > 0:
                        # 计算氢氧压力差
                        pressure_data["Pressure_Diff_bar"] = pressure_data[h2_press_col] - pressure_data[o2_press_col]
                        
                        # 创建压力差图表
                        fig_diff = px.line(pressure_data, x="Timestamp", y="Pressure_Diff_bar",
                                          title="氢氧压力差随时间变化",
                                          template=theme, height=height,
                                          labels={"Timestamp": "时间", "Pressure_Diff_bar": "氢氧压力差 (bar)"})
                        
                        # 添加警戒线 - 修改为新的警戒值和危险值
                        fig_diff.add_hline(y=25, line_dash="dash", line_color="orange",
                                          annotation_text="警戒值(25bar)")
                        fig_diff.add_hline(y=-0.2, line_dash="dash", line_color="orange",
                                          annotation_text="警戒值(-0.2bar)")
                        fig_diff.add_hline(y=30, line_dash="dash", line_color="red",
                                          annotation_text="危险值(30bar)")
                        fig_diff.add_hline(y=-0.5, line_dash="dash", line_color="red",
                                          annotation_text="危险值(-0.5bar)")
                        
                        st.plotly_chart(fig_diff, use_container_width=True)
                        
                        # 显示压力差统计信息
                        st.subheader("氢氧压力差统计")
                        col1, col2, col3, col4 = st.columns(4)
                        col1.metric("平均压力差", f"{pressure_data['Pressure_Diff_bar'].mean():.3f} bar")
                        col2.metric("最大压力差", f"{pressure_data['Pressure_Diff_bar'].max():.3f} bar")
                        col3.metric("最小压力差", f"{pressure_data['Pressure_Diff_bar'].min():.3f} bar")
                        col4.metric("压力差标准差", f"{pressure_data['Pressure_Diff_bar'].std():.3f} bar")
                        
                        # 检查压力差是否超过警戒值 - 使用新的警戒值
                        over_warning_high = (pressure_data['Pressure_Diff_bar'] > 25).sum()
                        over_warning_low = (pressure_data['Pressure_Diff_bar'] < -0.2).sum()
                        over_danger_high = (pressure_data['Pressure_Diff_bar'] > 30).sum()
                        over_danger_low = (pressure_data['Pressure_Diff_bar'] < -0.5).sum()
                        
                        if over_danger_high > 0 or over_danger_low > 0:
                            st.error(f"警告: 有 {over_danger_high + over_danger_low} 个数据点的压力差超过危险值(>30bar或<-0.5bar)")
                        elif over_warning_high > 0 or over_warning_low > 0:
                            st.warning(f"注意: 有 {over_warning_high + over_warning_low} 个数据点的压力差超过警戒值(>25bar或<-0.2bar)")
                        else:
                            st.success("氢氧压力差在安全范围内")
                    else:
                        st.warning("压力数据中没有有效数据")
            else:
                st.warning("温度数据中没有有效数据")
    
    with tab4:
        # 气体纯度分析
        h2_purity_cols = [col for col in df.columns if 'h2' in col.lower() and 'purity' in col.lower()]
        o2_purity_cols = [col for col in df.columns if 'o2' in col.lower() and 'purity' in col.lower()]
        h2_in_o2_cols = [col for col in df.columns if 'h2' in col.lower() and 'o2' in col.lower() and 'ppm' in col.lower()]
        
        if h2_purity_cols and o2_purity_cols and h2_in_o2_cols and "Timestamp" in df.columns:
            h2_purity_col = h2_purity_cols[0]
            o2_purity_col = o2_purity_cols[0]
            h2_in_o2_col = h2_in_o2_cols[0]
            
            valid_data = df[["Timestamp", h2_purity_col, o2_purity_col, h2_in_o2_col]].dropna()
            
            if len(valid_data) > 0:
                fig = make_subplots(rows=3, cols=1, 
                                   subplot_titles=("氢气纯度", "氧气纯度", "氧中氢含量"))
                
                # 氢气纯度 - 修改最低标准为99.7%
                fig.add_trace(go.Scatter(x=valid_data["Timestamp"], y=valid_data[h2_purity_col], 
                                        name="氢气纯度"), row=1, col=1)
                fig.add_hline(y=99.7, line_dash="dash", line_color="red", 
                             annotation_text="最低标准(99.7%)", row=1, col=1)
                
                # 氧气纯度 - 修改最低标准为99.2%
                fig.add_trace(go.Scatter(x=valid_data["Timestamp"], y=valid_data[o2_purity_col], 
                                        name="氧气纯度"), row=2, col=1)
                fig.add_hline(y=99.2, line_dash="dash", line_color="red", 
                             annotation_text="最低标准(99.2%)", row=2, col=1)
                
                # 氧中氢含量 - 修改警戒值为15000ppm
                fig.add_trace(go.Scatter(x=valid_data["Timestamp"], y=valid_data[h2_in_o2_col], 
                                        name="氧中氢含量"), row=3, col=1)
                fig.add_hline(y=15000, line_dash="dash", line_color="orange", 
                             annotation_text="警戒值(15000ppm)", row=3, col=1)
                fig.add_hline(y=20000, line_dash="dash", line_color="red", 
                             annotation_text="停机值(20000ppm)", row=3, col=1)
                
                fig.update_layout(height=height*1.8, template=theme, showlegend=False,
                                 xaxis3_title="时间", yaxis_title="纯度 (%)", yaxis3_title="氧中氢含量 (ppm)")
                st.plotly_chart(fig, use_container_width=True)
                
                # 纯度统计信息
                st.subheader("气体纯度统计")
                col1, col2, col3 = st.columns(3)
                col1.metric("平均氢气纯度", f"{valid_data[h2_purity_col].mean():.3f}%")
                col2.metric("平均氧气纯度", f"{valid_data[o2_purity_col].mean():.3f}%")
                col3.metric("平均氧中氢含量", f"{valid_data[h2_in_o2_col].mean():.0f} ppm")
            else:
                st.warning("气体纯度数据中没有有效数据")
    
    with tab5:
        create_advanced_visualizations(df, theme, height)

def create_dynamic_test_visualizations(df, theme, height):
    """创建动态响应测试可视化"""
    st.header("📊 动态响应测试分析")
    
    # 高频数据需要降采样以提高性能
    if len(df) > 10000:
        df_sampled = df.iloc[::10, :]  # 每10个点取一个
        st.info(f"数据量较大({len(df)}行)，已降采样至{len(df_sampled)}行以提高性能")
    else:
        df_sampled = df
    
    # 创建电压电流响应图
    voltage_cols = [col for col in df.columns if 'voltage' in col.lower() or '电压' in col.lower()]
    current_cols = [col for col in df.columns if 'current' in col.lower() or '电流' in col.lower()]
    
    if voltage_cols and current_cols and "Timestamp" in df.columns:
        volt_col = voltage_cols[0]
        curr_col = current_cols[0]
        
        valid_data = df_sampled[["Timestamp", volt_col, curr_col]].dropna()
        
        if len(valid_data) > 0:
            fig = make_subplots(rows=2, cols=1, subplot_titles=("电压响应", "电流响应"))
            
            fig.add_trace(go.Scatter(x=valid_data["Timestamp"], y=valid_data[volt_col], 
                                    name="电压"), row=1, col=1)
            fig.add_trace(go.Scatter(x=valid_data["Timestamp"], y=valid_data[curr_col], 
                                    name="电流"), row=2, col=1)
            
            fig.update_layout(height=height, template=theme, title="动态响应特性",
                             xaxis_title="时间", xaxis2_title="时间",
                             yaxis_title="电压 (V)", yaxis2_title="电流 (A)")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("电压或电流数据中没有有效数据")
    
    # 电压时间变化分析
    if voltage_cols and "Timestamp" in df.columns:
        volt_col = voltage_cols[0]
        valid_data = df_sampled[["Timestamp", volt_col]].dropna()
        
        if len(valid_data) > 0:
            fig_voltage_time = px.line(valid_data, x="Timestamp", y=volt_col,
                                     title="电压随时间变化",
                                     template=theme, height=height,
                                     labels={"Timestamp": "时间", volt_col: f"{volt_col} (V)"})
            st.plotly_chart(fig_voltage_time, use_container_width=True)
        else:
            st.warning("电压或时间数据中没有有效数据")
    
    # 电流时间变化分析
    if current_cols and "Timestamp" in df.columns:
        curr_col = current_cols[0]
        valid_data = df_sampled[["Timestamp", curr_col]].dropna()
        
        if len(valid_data) > 0:
            fig_current_time = px.line(valid_data, x="Timestamp", y=curr_col,
                                     title="电流随时间变化",
                                     template=theme, height=height,
                                     labels={"Timestamp": "时间", curr_col: f"{curr_col} (A)"})
            st.plotly_chart(fig_current_time, use_container_width=True)
        else:
            st.warning("电流或时间数据中没有有效数据")
    
    # 压力响应
    h2_pressure_cols = [col for col in df.columns if 'h2' in col.lower() and 'pressure' in col.lower()]
    o2_pressure_cols = [col for col in df.columns if 'o2' in col.lower() and 'pressure' in col.lower()]
    
    if h2_pressure_cols and o2_pressure_cols and "Timestamp" in df.columns:
        h2_press_col = h2_pressure_cols[0]
        o2_press_col = o2_pressure_cols[0]
        
        valid_data = df_sampled[["Timestamp", h2_press_col, o2_press_col]].dropna()
        
        if len(valid_data) > 0:
            fig2 = px.line(valid_data, x="Timestamp", y=[h2_press_col, o2_press_col],
                          title="压力动态响应", template=theme, height=height,
                          labels={"Timestamp": "时间", "value": "压力 (bar)"})
            st.plotly_chart(fig2, use_container_width=True)
            
            # 氢氧压力差分析 - 使用新的警戒值和危险值
            valid_data["Pressure_Diff_bar"] = valid_data[h2_press_col] - valid_data[o2_press_col]
            fig_diff = px.line(valid_data, x="Timestamp", y="Pressure_Diff_bar",
                              title="氢氧压力差动态响应", template=theme, height=height,
                              labels={"Timestamp": "时间", "Pressure_Diff_bar": "氢氧压力差 (bar)"})
            
            # 添加警戒线 - 修改为新的警戒值和危险值
            fig_diff.add_hline(y=25, line_dash="dash", line_color="orange",
                              annotation_text="警戒值(25bar)")
            fig_diff.add_hline(y=-0.2, line_dash="dash", line_color="orange",
                              annotation_text="警戒值(-0.2bar)")
            fig_diff.add_hline(y=30, line_dash="dash", line_color="red",
                              annotation_text="危险值(30bar)")
            fig_diff.add_hline(y=-0.5, line_dash="dash", line_color="red",
                              annotation_text="危险值(-0.5bar)")
            
            st.plotly_chart(fig_diff, use_container_width=True)
        else:
            st.warning("压力数据中没有有效数据")
    
    # 气体流量响应
    h2_flow_cols = [col for col in df.columns if 'h2' in col.lower() and 'flow' in col.lower()]
    o2_flow_cols = [col for col in df.columns if 'o2' in col.lower() and 'flow' in col.lower()]
    
    if h2_flow_cols and o2_flow_cols and "Timestamp" in df.columns:
        h2_flow_col = h2_flow_cols[0]
        o2_flow_col = o2_flow_cols[0]
        
        valid_data = df_sampled[["Timestamp", h2_flow_col, o2_flow_col]].dropna()
        
        if len(valid_data) > 0:
            fig3 = px.line(valid_data, x="Timestamp", y=[h2_flow_col, o2_flow_col],
                          title="气体流量动态响应", template=theme, height=height,
                          labels={"Timestamp": "时间", "value": "流量 (Nm³/h)"})
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.warning("气体流量数据中没有有效数据")
    
    # 添加高级分析
    create_advanced_visualizations(df, theme, height)

def create_endurance_test_visualizations(df, theme, height):
    """创建长时间运行测试可视化"""
    st.header("⏱️ 长时间运行测试分析")
    
    # 效率衰减分析
    efficiency_cols = [col for col in df.columns if 'efficiency' in col.lower() or '效率' in col.lower()]
    if efficiency_cols and "Timestamp" in df.columns:
        eff_col = efficiency_cols[0]
        valid_data = df[["Timestamp", eff_col]].dropna()
        
        if len(valid_data) > 0:
            fig1 = px.line(valid_data, x="Timestamp", y=eff_col,
                          title="系统效率随时间变化", template=theme, height=height,
                          labels={"Timestamp": "时间", eff_col: f"{eff_col} (%)"})
            st.plotly_chart(fig1, use_container_width=True)
        else:
            st.warning("效率数据中没有有效数据")
    
    # 产氢量分析
    h2_flow_cols = [col for col in df.columns if 'h2' in col.lower() and 'flow' in col.lower()]
    if h2_flow_cols and "Timestamp" in df.columns:
        h2_flow_col = h2_flow_cols[0]
        valid_data = df[["Timestamp", h2_flow_col]].dropna()
        
        if len(valid_data) > 0:
            fig2 = px.line(valid_data, x="Timestamp", y=h2_flow_col,
                          title="产氢量随时间变化", template=theme, height=height,
                          labels={"Timestamp": "时间", h2_flow_col: f"{h2_flow_col} (Nm³/h)"})
            st.plotly_chart(fig2, use_container_width=True)
            
            # 计算总产氢量
            if len(valid_data) > 1:
                time_diff_hours = (valid_data["Timestamp"].iloc[-1] - valid_data["Timestamp"].iloc[0]).total_seconds() / 3600
                avg_h2_flow = valid_data[h2_flow_col].mean()
                total_h2_production = avg_h2_flow * time_diff_hours
                st.metric("估算总产氢量", f"{total_h2_production:.2f} Nm³")
        else:
            st.warning("氢气流量数据中没有有效数据")
    
    # 电压时间变化分析
    voltage_cols = [col for col in df.columns if 'voltage' in col.lower() or '电压' in col.lower()]
    if voltage_cols and "Timestamp" in df.columns:
        volt_col = voltage_cols[0]
        valid_data = df[["Timestamp", volt_col]].dropna()
        
        if len(valid_data) > 0:
            fig_voltage_time = px.line(valid_data, x="Timestamp", y=volt_col,
                                     title="电压随时间变化",
                                     template=theme, height=height,
                                     labels={"Timestamp": "时间", volt_col: f"{volt_col} (V)"})
            st.plotly_chart(fig_voltage_time, use_container_width=True)
        else:
            st.warning("电压数据中没有有效数据")
    
    # 电流时间变化分析
    current_cols = [col for col in df.columns if 'current' in col.lower() or '电流' in col.lower()]
    if current_cols and "Timestamp" in df.columns:
        curr_col = current_cols[0]
        valid_data = df[["Timestamp", curr_col]].dropna()
        
        if len(valid_data) > 0:
            fig_current_time = px.line(valid_data, x="Timestamp", y=curr_col,
                                     title="电流随时间变化",
                                     template=theme, height=height,
                                     labels={"Timestamp": "时间", curr_col: f"{curr_col} (A)"})
            st.plotly_chart(fig_current_time, use_container_width=True)
        else:
            st.warning("电流数据中没有有效数据")
    
    # 氢氧压力差分析 - 使用新的警戒值和危险值
    h2_pressure_cols = [col for col in df.columns if 'h2' in col.lower() and 'pressure' in col.lower()]
    o2_pressure_cols = [col for col in df.columns if 'o2' in col.lower() and 'pressure' in col.lower()]
    
    if h2_pressure_cols and o2_pressure_cols and "Timestamp" in df.columns:
        h2_press_col = h2_pressure_cols[0]
        o2_press_col = o2_pressure_cols[0]
        
        valid_data = df[["Timestamp", h2_press_col, o2_press_col]].dropna()
        
        if len(valid_data) > 0:
            valid_data["Pressure_Diff_bar"] = valid_data[h2_press_col] - valid_data[o2_press_col]
            fig_diff = px.line(valid_data, x="Timestamp", y="Pressure_Diff_bar",
                              title="氢氧压力差随时间变化", template=theme, height=height,
                              labels={"Timestamp": "时间", "Pressure_Diff_bar": "氢氧压力差 (bar)"})
            
            # 添加警戒线 - 修改为新的警戒值和危险值
            fig_diff.add_hline(y=25, line_dash="dash", line_color="orange",
                              annotation_text="警戒值(25bar)")
            fig_diff.add_hline(y=-0.2, line_dash="dash", line_color="orange",
                              annotation_text="警戒值(-0.2bar)")
            fig_diff.add_hline(y=30, line_dash="dash", line_color="red",
                              annotation_text="危险值(30bar)")
            fig_diff.add_hline(y=-0.5, line_dash="dash", line_color="red",
                              annotation_text="危险值(-0.5bar)")
            
            st.plotly_chart(fig_diff, use_container_width=True)
            
            # 显示压力差统计信息
            st.subheader("氢氧压力差统计")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("平均压力差", f"{valid_data['Pressure_Diff_bar'].mean():.3f} bar")
            col2.metric("最大压力差", f"{valid_data['Pressure_Diff_bar'].max():.3f} bar")
            col3.metric("最小压力差", f"{valid_data['Pressure_Diff_bar'].min():.3f} bar")
            col4.metric("压力差标准差", f"{valid_data['Pressure_Diff_bar'].std():.3f} bar")
        else:
            st.warning("压力数据中没有有效数据")
    
    # 气体纯度分析
    h2_purity_cols = [col for col in df.columns if 'h2' in col.lower() and 'purity' in col.lower()]
    o2_purity_cols = [col for col in df.columns if 'o2' in col.lower() and 'purity' in col.lower()]
    
    if h2_purity_cols and o2_purity_cols and "Timestamp" in df.columns:
        h2_purity_col = h2_purity_cols[0]
        o2_purity_col = o2_purity_cols[0]
        
        valid_data = df[["Timestamp", h2_purity_col, o2_purity_col]].dropna()
        
        if len(valid_data) > 0:
            purity_data = valid_data[[h2_purity_col, o2_purity_col]].copy()
            purity_data.columns = ['氢气纯度', '氧气纯度']
            
            fig_purity = px.line(valid_data, x="Timestamp", y=[h2_purity_col, o2_purity_col],
                               title="气体纯度随时间变化", template=theme, height=height,
                               labels={"Timestamp": "时间", "value": "纯度 (%)"})
            st.plotly_chart(fig_purity, use_container_width=True)
        else:
            st.warning("气体纯度数据中没有有效数据")
    
    # 添加高级分析
    create_advanced_visualizations(df, theme, height)

def create_startup_test_visualizations(df, theme, height):
    """创建启动与边界测试可视化"""
    st.header("🚀 启动与边界测试分析")
    
    # 启动过程分析
    voltage_cols = [col for col in df.columns if 'voltage' in col.lower() or '电压' in col.lower()]
    current_cols = [col for col in df.columns if 'current' in col.lower() or '电流' in col.lower()]
    
    if voltage_cols and current_cols and "Timestamp" in df.columns:
        volt_col = voltage_cols[0]
        curr_col = current_cols[0]
        
        valid_data = df[["Timestamp", curr_col, volt_col]].dropna()
        
        if len(valid_data) > 0:
            fig1 = px.line(valid_data, x="Timestamp", y=[curr_col, volt_col],
                          title="启动过程电流电压变化", template=theme, height=height,
                          labels={"Timestamp": "时间", "value": "值"})
            st.plotly_chart(fig1, use_container_width=True)
        else:
            st.warning("电压或电流数据中没有有效数据")
    
    # 温度变化分析
    temp_in_cols = [col for col in df.columns if 'temp' in col.lower() and 'in' in col.lower()]
    temp_out_cols = [col for col in df.columns if 'temp' in col.lower() and 'out' in col.lower()]
    
    if temp_in_cols and temp_out_cols and "Timestamp" in df.columns:
        temp_in_col = temp_in_cols[0]
        temp_out_col = temp_out_cols[0]
        
        valid_data = df[["Timestamp", temp_in_col, temp_out_col]].dropna()
        
        if len(valid_data) > 0:
            fig2 = px.line(valid_data, x="Timestamp", y=[temp_in_col, temp_out_col],
                          title="启动过程温度变化", template=theme, height=height,
                          labels={"Timestamp": "时间", "value": "温度 (°C)"})
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.warning("温度数据中没有有效数据")
    
    # 压力变化分析
    h2_pressure_cols = [col for col in df.columns if 'h2' in col.lower() and 'pressure' in col.lower()]
    o2_pressure_cols = [col for col in df.columns if 'o2' in col.lower() and 'pressure' in col.lower()]
    
    if h2_pressure_cols and o2_pressure_cols and "Timestamp" in df.columns:
        h2_press_col = h2_pressure_cols[0]
        o2_press_col = o2_pressure_cols[0]
        
        valid_data = df[["Timestamp", h2_press_col, o2_press_col]].dropna()
        
        if len(valid_data) > 0:
            fig3 = px.line(valid_data, x="Timestamp", y=[h2_press_col, o2_press_col],
                          title="启动过程压力变化", template=theme, height=height,
                          labels={"Timestamp": "时间", "value": "压力 (bar)"})
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.warning("压力数据中没有有效数据")
    
    # 气体流量分析
    h2_flow_cols = [col for col in df.columns if 'h2' in col.lower() and 'flow' in col.lower()]
    o2_flow_cols = [col for col in df.columns if 'o2' in col.lower() and 'flow' in col.lower()]
    
    if h2_flow_cols and o2_flow_cols and "Timestamp" in df.columns:
        h2_flow_col = h2_flow_cols[0]
        o2_flow_col = o2_flow_cols[0]
        
        valid_data = df[["Timestamp", h2_flow_col, o2_flow_col]].dropna()
        
        if len(valid_data) > 0:
            fig4 = px.line(valid_data, x="Timestamp", y=[h2_flow_col, o2_flow_col],
                          title="启动过程气体流量变化", template=theme, height=height,
                          labels={"Timestamp": "时间", "value": "流量 (Nm³/h)"})
            st.plotly_chart(fig4, use_container_width=True)
        else:
            st.warning("气体流量数据中没有有效数据")
    
    # 边界条件分析
    efficiency_cols = [col for col in df.columns if 'efficiency' in col.lower() or '效率' in col.lower()]
    current_cols = [col for col in df.columns if 'current' in col.lower() or '电流' in col.lower()]
    
    if efficiency_cols and current_cols:
        eff_col = efficiency_cols[0]
        curr_col = current_cols[0]
        
        valid_data = df[[curr_col, eff_col]].dropna()
        
        if len(valid_data) > 0:
            fig5 = px.scatter(valid_data, x=curr_col, y=eff_col,
                             title="不同电流下的效率", template=theme, height=height,
                             labels={curr_col: f"{curr_col} (A)", eff_col: f"{eff_col} (%)"})
            st.plotly_chart(fig5, use_container_width=True)
        else:
            st.warning("效率或电流数据中没有有效数据")
    
    # 添加高级分析
    create_advanced_visualizations(df, theme, height)

def create_safety_test_visualizations(df, theme, height):
    """创建安全测试可视化"""
    st.header("🛡️ 安全测试分析")
    
    # 安全参数监控
    h2_pressure_cols = [col for col in df.columns if 'h2' in col.lower() and 'pressure' in col.lower()]
    o2_pressure_cols = [col for col in df.columns if 'o2' in col.lower() and 'pressure' in col.lower()]
    
    if h2_pressure_cols and o2_pressure_cols and "Timestamp" in df.columns:
        h2_press_col = h2_pressure_cols[0]
        o2_press_col = o2_pressure_cols[0]
        
        valid_data = df[["Timestamp", h2_press_col, o2_press_col]].dropna()
        
        if len(valid_data) > 0:
            valid_data["Pressure_Diff_bar"] = valid_data[h2_press_col] - valid_data[o2_press_col]
            
            fig1 = px.line(valid_data, x="Timestamp", y="Pressure_Diff_bar",
                          title="氢氧压力差安全监控", template=theme, height=height,
                          labels={"Timestamp": "时间", "Pressure_Diff_bar": "氢氧压力差 (bar)"})
            # 添加警戒线 - 修改为新的警戒值和危险值
            fig1.add_hline(y=25, line_dash="dash", line_color="orange",
                          annotation_text="警戒值(25bar)")
            fig1.add_hline(y=-0.2, line_dash="dash", line_color="orange",
                          annotation_text="警戒值(-0.2bar)")
            fig1.add_hline(y=30, line_dash="dash", line_color="red",
                          annotation_text="危险值(30bar)")
            fig1.add_hline(y=-0.5, line_dash="dash", line_color="red",
                          annotation_text="危险值(-0.5bar)")
            st.plotly_chart(fig1, use_container_width=True)
        else:
            st.warning("压力数据中没有有效数据")
    
    # 氧中氢含量监控 - 修改警戒值为15000ppm
    h2_in_o2_cols = [col for col in df.columns if 'h2' in col.lower() and 'o2' in col.lower() and 'ppm' in col.lower()]
    if h2_in_o2_cols and "Timestamp" in df.columns:
        h2_in_o2_col = h2_in_o2_cols[0]
        
        valid_data = df[["Timestamp", h2_in_o2_col]].dropna()
        
        if len(valid_data) > 0:
            fig2 = px.line(valid_data, x="Timestamp", y=h2_in_o2_col,
                          title="氧中氢含量安全监控", template=theme, height=height,
                          labels={"Timestamp": "时间", h2_in_o2_col: f"{h2_in_o2_col} (ppm)"})
            fig2.add_hline(y=15000, line_dash="dash", line_color="orange",
                          annotation_text="警戒值(15000ppm)")
            fig2.add_hline(y=20000, line_dash="dash", line_color="red",
                          annotation_text="停机值(20000ppm)")
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.warning("氧中氢含量数据中没有有效数据")
    
    # 温度安全监控
    temp_in_cols = [col for col in df.columns if 'temp' in col.lower() and 'in' in col.lower()]
    temp_out_cols = [col for col in df.columns if 'temp' in col.lower() and 'out' in col.lower()]
    
    if temp_in_cols and temp_out_cols and "Timestamp" in df.columns:
        temp_in_col = temp_in_cols[0]
        temp_out_col = temp_out_cols[0]
        
        valid_data = df[["Timestamp", temp_in_col, temp_out_col]].dropna()
        
        if len(valid_data) > 0:
            fig3 = px.line(valid_data, x="Timestamp", y=[temp_in_col, temp_out_col],
                          title="温度安全监控", template=theme, height=height,
                          labels={"Timestamp": "时间", "value": "温度 (°C)"})
            fig3.add_hline(y=80, line_dash="dash", line_color="orange",
                          annotation_text="高温警戒值(80°C)")
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.warning("温度数据中没有有效数据")
    
    # 电压电流安全监控
    voltage_cols = [col for col in df.columns if 'voltage' in col.lower() or '电压' in col.lower()]
    current_cols = [col for col in df.columns if 'current' in col.lower() or '电流' in col.lower()]
    
    if voltage_cols and current_cols and "Timestamp" in df.columns:
        volt_col = voltage_cols[0]
        curr_col = current_cols[0]
        
        valid_data = df[["Timestamp", curr_col, volt_col]].dropna()
        
        if len(valid_data) > 0:
            fig4 = make_subplots(rows=2, cols=1, subplot_titles=("电流安全监控", "电压安全监控"))
            
            fig4.add_trace(go.Scatter(x=valid_data["Timestamp"], y=valid_data[curr_col], 
                                     name="电流"), row=1, col=1)
            fig4.add_hline(y=valid_data[curr_col].mean() * 1.2, line_dash="dash", line_color="orange",
                          annotation_text="过流警戒值", row=1, col=1)
            
            fig4.add_trace(go.Scatter(x=valid_data["Timestamp"], y=valid_data[volt_col], 
                                     name="电压"), row=2, col=1)
            fig4.add_hline(y=valid_data[volt_col].mean() * 1.15, line_dash="dash", line_color="orange",
                          annotation_text="过压警戒值", row=2, col=1)
            
            fig4.update_layout(height=height, template=theme,
                              xaxis_title="时间", xaxis2_title="时间",
                              yaxis_title="电流 (A)", yaxis2_title="电压 (V)")
            st.plotly_chart(fig4, use_container_width=True)
        else:
            st.warning("电压或电流数据中没有有效数据")
    
    # 添加高级分析
    create_advanced_visualizations(df, theme, height)

# 性能指标计算函数
def calculate_performance_metrics(df, test_type):
    """计算关键性能指标"""
    st.header("📋 性能指标分析")
    
    metrics = {}
    
    # 查找相关列
    power_cols = [col for col in df.columns if 'power' in col.lower() or '功率' in col.lower()]
    h2_flow_cols = [col for col in df.columns if 'h2' in col.lower() and 'flow' in col.lower()]
    h2_purity_cols = [col for col in df.columns if 'h2' in col.lower() and 'purity' in col.lower()]
    voltage_cols = [col for col in df.columns if 'voltage' in col.lower() or '电压' in col.lower()]
    current_cols = [col for col in df.columns if 'current' in col.lower() or '电流' in col.lower()]
    h2_pressure_cols = [col for col in df.columns if 'h2' in col.lower() and 'pressure' in col.lower()]
    o2_pressure_cols = [col for col in df.columns if 'o2' in col.lower() and 'pressure' in col.lower()]
    o2_flow_cols = [col for col in df.columns if 'o2' in col.lower() and 'flow' in col.lower()]
    efficiency_cols = [col for col in df.columns if 'efficiency' in col.lower() or '效率' in col.lower()]
    h2_in_o2_cols = [col for col in df.columns if 'h2' in col.lower() and 'o2' in col.lower() and 'ppm' in col.lower()]
    temp_out_cols = [col for col in df.columns if 'temp' in col.lower() and 'out' in col.lower()]
    
    if test_type == "静态性能测试":
        if power_cols and h2_flow_cols:
            power_col = power_cols[0]
            h2_flow_col = h2_flow_cols[0]
            # 确保数据有效
            valid_data = df[[power_col, h2_flow_col]].dropna()
            if len(valid_data) > 0:
                # 计算直流电耗 (kWh/Nm³)
                dc_consumption = valid_data[power_col] / valid_data[h2_flow_col]
                metrics["平均直流电耗"] = f"{dc_consumption.mean():.2f} kWh/Nm³"
                metrics["直流电耗范围"] = f"{dc_consumption.min():.2f} - {dc_consumption.max():.2f} kWh/Nm³"
        
        if h2_purity_cols:
            h2_purity_col = h2_purity_cols[0]
            valid_data = df[[h2_purity_col]].dropna()
            if len(valid_data) > 0:
                metrics["平均氢气纯度"] = f"{valid_data[h2_purity_col].mean():.3f}%"
                metrics["最低氢气纯度"] = f"{valid_data[h2_purity_col].min():.3f}%"
        
        # 电压和电流统计
        if voltage_cols:
            volt_col = voltage_cols[0]
            valid_data = df[[volt_col]].dropna()
            if len(valid_data) > 0:
                metrics["平均电压"] = f"{valid_data[volt_col].mean():.2f} V"
                metrics["电压波动范围"] = f"{valid_data[volt_col].max() - valid_data[volt_col].min():.2f} V"
        
        if current_cols:
            curr_col = current_cols[0]
            valid_data = df[[curr_col]].dropna()
            if len(valid_data) > 0:
                metrics["平均电流"] = f"{valid_data[curr_col].mean():.2f} A"
                metrics["电流波动范围"] = f"{valid_data[curr_col].max() - valid_data[curr_col].min():.2f} A"
        
        # 氢氧压力差统计
        if h2_pressure_cols and o2_pressure_cols:
            h2_press_col = h2_pressure_cols[0]
            o2_press_col = o2_pressure_cols[0]
            valid_data = df[[h2_press_col, o2_press_col]].dropna()
            if len(valid_data) > 0:
                pressure_diff = valid_data[h2_press_col] - valid_data[o2_press_col]
                metrics["平均氢氧压力差"] = f"{pressure_diff.mean():.3f} bar"
                metrics["最大氢氧压力差"] = f"{pressure_diff.max():.3f} bar"
                metrics["氢氧压力差波动范围"] = f"{pressure_diff.max() - pressure_diff.min():.3f} bar"
        
        # 气体流量统计
        if h2_flow_cols:
            h2_flow_col = h2_flow_cols[0]
            valid_data = df[[h2_flow_col]].dropna()
            if len(valid_data) > 0:
                metrics["平均氢气流量"] = f"{valid_data[h2_flow_col].mean():.3f} Nm³/h"
                metrics["最大氢气流量"] = f"{valid_data[h2_flow_col].max():.3f} Nm³/h"
        
        if o2_flow_cols:
            o2_flow_col = o2_flow_cols[0]
            valid_data = df[[o2_flow_col]].dropna()
            if len(valid_data) > 0:
                metrics["平均氧气流量"] = f"{valid_data[o2_flow_col].mean():.3f} Nm³/h"
                metrics["最大氧气流量"] = f"{valid_data[o2_flow_col].max():.3f} Nm³/h"
    
    elif test_type == "动态响应测试":
        if voltage_cols:
            volt_col = voltage_cols[0]
            valid_data = df[[volt_col]].dropna()
            if len(valid_data) > 0:
                # 计算响应时间 (假设数据中包含阶跃变化)
                metrics["电压波动范围"] = f"{valid_data[volt_col].max() - valid_data[volt_col].min():.2f} V"
                metrics["平均电压"] = f"{valid_data[volt_col].mean():.2f} V"
        
        if current_cols:
            curr_col = current_cols[0]
            valid_data = df[[curr_col]].dropna()
            if len(valid_data) > 0:
                metrics["电流波动范围"] = f"{valid_data[curr_col].max() - valid_data[curr_col].min():.2f} A"
                metrics["平均电流"] = f"{valid_data[curr_col].mean():.2f} A"
        
        # 氢氧压力差统计
        if h2_pressure_cols and o2_pressure_cols:
            h2_press_col = h2_pressure_cols[0]
            o2_press_col = o2_pressure_cols[0]
            valid_data = df[[h2_press_col, o2_press_col]].dropna()
            if len(valid_data) > 0:
                pressure_diff = valid_data[h2_press_col] - valid_data[o2_press_col]
                metrics["平均氢氧压力差"] = f"{pressure_diff.mean():.3f} bar"
                metrics["最大氢氧压力差"] = f"{pressure_diff.max():.3f} bar"
                metrics["氢氧压力差响应时间"] = "需进一步分析"  # 这里可以添加具体的响应时间计算逻辑
        
        # 气体流量响应统计
        if h2_flow_cols:
            h2_flow_col = h2_flow_cols[0]
            valid_data = df[[h2_flow_col]].dropna()
            if len(valid_data) > 0:
                metrics["氢气流量响应时间"] = "需进一步分析"
                metrics["平均氢气流量"] = f"{valid_data[h2_flow_col].mean():.3f} Nm³/h"
    
    elif test_type == "长时间运行测试":
        if efficiency_cols and len(df) > 1:
            eff_col = efficiency_cols[0]
            valid_data = df[[eff_col]].dropna()
            if len(valid_data) > 0:
                initial_eff = valid_data[eff_col].iloc[0]
                final_eff = valid_data[eff_col].iloc[-1]
                degradation = ((initial_eff - final_eff) / initial_eff) * 100
                metrics["效率衰减"] = f"{degradation:.2f}%"
        
        # 电压和电流统计
        if voltage_cols:
            volt_col = voltage_cols[0]
            valid_data = df[[volt_col]].dropna()
            if len(valid_data) > 0:
                metrics["平均电压"] = f"{valid_data[volt_col].mean():.2f} V"
                metrics["电压变化趋势"] = f"{valid_data[volt_col].iloc[-1] - valid_data[volt_col].iloc[0]:.2f} V"
        
        if current_cols:
            curr_col = current_cols[0]
            valid_data = df[[curr_col]].dropna()
            if len(valid_data) > 0:
                metrics["平均电流"] = f"{valid_data[curr_col].mean():.2f} A"
                metrics["电流变化趋势"] = f"{valid_data[curr_col].iloc[-1] - valid_data[curr_col].iloc[0]:.2f} A"
        
        # 氢氧压力差统计
        if h2_pressure_cols and o2_pressure_cols:
            h2_press_col = h2_pressure_cols[0]
            o2_press_col = o2_pressure_cols[0]
            valid_data = df[[h2_press_col, o2_press_col]].dropna()
            if len(valid_data) > 0:
                pressure_diff = valid_data[h2_press_col] - valid_data[o2_press_col]
                metrics["平均氢氧压力差"] = f"{pressure_diff.mean():.3f} bar"
                metrics["氢氧压力差变化趋势"] = f"{pressure_diff.iloc[-1] - pressure_diff.iloc[0]:.3f} bar"
        
        # 气体纯度统计
        if h2_purity_cols:
            h2_purity_col = h2_purity_cols[0]
            valid_data = df[[h2_purity_col]].dropna()
            if len(valid_data) > 0:
                metrics["氢气纯度变化"] = f"{valid_data[h2_purity_col].iloc[-1] - valid_data[h2_purity_col].iloc[0]:.3f}%"
        
        # 总产氢量估算
        if h2_flow_cols and len(df) > 1 and "Timestamp" in df.columns:
            h2_flow_col = h2_flow_cols[0]
            valid_data = df[["Timestamp", h2_flow_col]].dropna()
            if len(valid_data) > 1:
                time_diff_hours = (valid_data["Timestamp"].iloc[-1] - valid_data["Timestamp"].iloc[0]).total_seconds() / 3600
                avg_h2_flow = valid_data[h2_flow_col].mean()
                total_h2_production = avg_h2_flow * time_diff_hours
                metrics["估算总产氢量"] = f"{total_h2_production:.2f} Nm³"
    
    elif test_type == "启动与边界测试":
        if current_cols:
            curr_col = current_cols[0]
            valid_data = df[[curr_col]].dropna()
            if len(valid_data) > 0:
                metrics["最大电流"] = f"{valid_data[curr_col].max():.2f} A"
                metrics["最小电流"] = f"{valid_data[curr_col].min():.2f} A"
        
        if voltage_cols:
            volt_col = voltage_cols[0]
            valid_data = df[[volt_col]].dropna()
            if len(valid_data) > 0:
                metrics["最大电压"] = f"{valid_data[volt_col].max():.2f} V"
                metrics["最小电压"] = f"{valid_data[volt_col].min():.2f} V"
        
        # 启动时间分析
        if "Timestamp" in df.columns and current_cols:
            curr_col = current_cols[0]
            valid_data = df[["Timestamp", curr_col]].dropna()
            if len(valid_data) > 0:
                # 简单的启动时间估算（从最小电流到稳定电流）
                min_current = valid_data[curr_col].min()
                max_current = valid_data[curr_col].max()
                stable_threshold = min_current + 0.8 * (max_current - min_current)
                
                start_time = valid_data[valid_data[curr_col] >= stable_threshold]["Timestamp"].iloc[0]
                metrics["启动时间"] = f"{(start_time - valid_data['Timestamp'].iloc[0]).total_seconds():.1f} 秒"
    
    elif test_type == "安全测试":
        # 安全相关指标
        if h2_pressure_cols and o2_pressure_cols:
            h2_press_col = h2_pressure_cols[0]
            o2_press_col = o2_pressure_cols[0]
            valid_data = df[[h2_press_col, o2_press_col]].dropna()
            if len(valid_data) > 0:
                pressure_diff = valid_data[h2_press_col] - valid_data[o2_press_col]
                metrics["最大氢氧压力差"] = f"{pressure_diff.max():.3f} bar"
                metrics["超过警戒值次数"] = f"{(pressure_diff.abs() > 25).sum() + (pressure_diff < -0.2).sum()} 次"
                metrics["超过危险值次数"] = f"{(pressure_diff.abs() > 30).sum() + (pressure_diff < -0.5).sum()} 次"
        
        if h2_in_o2_cols:
            h2_in_o2_col = h2_in_o2_cols[0]
            valid_data = df[[h2_in_o2_col]].dropna()
            if len(valid_data) > 0:
                metrics["最大氧中氢含量"] = f"{valid_data[h2_in_o2_col].max():.0f} ppm"
                metrics["超过警戒值次数"] = f"{(valid_data[h2_in_o2_col] > 15000).sum()} 次"
                metrics["超过停机值次数"] = f"{(valid_data[h2_in_o2_col] > 20000).sum()} 次"
        
        if temp_out_cols:
            temp_out_col = temp_out_cols[0]
            valid_data = df[[temp_out_col]].dropna()
            if len(valid_data) > 0:
                metrics["最高温度"] = f"{valid_data[temp_out_col].max():.1f} °C"
                metrics["超过高温警戒次数"] = f"{(valid_data[temp_out_col] > 80).sum()} 次"
    
    # 显示指标
    if metrics:
        cols = st.columns(min(4, len(metrics)))
        for i, (key, value) in enumerate(metrics.items()):
            cols[i % 4].metric(label=key, value=value)
    else:
        st.info("无法计算关键性能指标，请检查数据列是否完整")

# 并行生成图表的辅助函数
def generate_chart_parallel(args):
    """并行生成图表的辅助函数"""
    func, params = args
    return func(**params)

# 图表生成函数 - 优化版
def generate_charts_for_pdf_fast(df, test_type, temp_dir, theme):
    """快速生成图表并保存为图片，用于PDF报告"""
    charts_info = []
    
    # 定义要生成的图表列表
    chart_tasks = []
    
    # 通用图表 - 电压电流特性
    current_cols = [col for col in df.columns if 'current' in col.lower() or '电流' in col.lower()]
    voltage_cols = [col for col in df.columns if 'voltage' in col.lower() or '电压' in col.lower()]
    
    if current_cols and voltage_cols:
        chart_tasks.append({
            'func': create_voltage_current_chart,
            'params': {'df': df, 'temp_dir': temp_dir, 'theme': theme, 
                      'current_col': current_cols[0], 'voltage_col': voltage_cols[0]}
        })
    
    # 时间序列图表
    if "Timestamp" in df.columns:
        # 电压随时间变化
        if voltage_cols:
            chart_tasks.append({
                'func': create_voltage_time_chart,
                'params': {'df': df, 'temp_dir': temp_dir, 'theme': theme, 'voltage_col': voltage_cols[0]}
            })
        
        # 电流随时间变化
        if current_cols:
            chart_tasks.append({
                'func': create_current_time_chart,
                'params': {'df': df, 'temp_dir': temp_dir, 'theme': theme, 'current_col': current_cols[0]}
            })
    
    # 氢氧压力差分析
    h2_pressure_cols = [col for col in df.columns if 'h2' in col.lower() and 'pressure' in col.lower()]
    o2_pressure_cols = [col for col in df.columns if 'o2' in col.lower() and 'pressure' in col.lower()]
    
    if h2_pressure_cols and o2_pressure_cols:
        chart_tasks.append({
            'func': create_pressure_diff_chart,
            'params': {'df': df, 'temp_dir': temp_dir, 'theme': theme, 
                      'h2_press_col': h2_pressure_cols[0], 'o2_press_col': o2_pressure_cols[0]}
        })
    
    # 气体流量分析
    h2_flow_cols = [col for col in df.columns if 'h2' in col.lower() and 'flow' in col.lower()]
    o2_flow_cols = [col for col in df.columns if 'o2' in col.lower() and 'flow' in col.lower()]
    
    if h2_flow_cols and o2_flow_cols and "Timestamp" in df.columns:
        chart_tasks.append({
            'func': create_gas_flow_chart,
            'params': {'df': df, 'temp_dir': temp_dir, 'theme': theme, 
                      'h2_flow_col': h2_flow_cols[0], 'o2_flow_col': o2_flow_cols[0]}
        })
    
    # 根据测试类型生成特定图表
    if test_type == "静态性能测试":
        # 气体纯度分析
        h2_purity_cols = [col for col in df.columns if 'h2' in col.lower() and 'purity' in col.lower()]
        o2_purity_cols = [col for col in df.columns if 'o2' in col.lower() and 'purity' in col.lower()]
        h2_in_o2_cols = [col for col in df.columns if 'h2' in col.lower() and 'o2' in col.lower() and 'ppm' in col.lower()]
        
        if h2_purity_cols and o2_purity_cols and h2_in_o2_cols and "Timestamp" in df.columns:
            chart_tasks.append({
                'func': create_gas_purity_chart,
                'params': {'df': df, 'temp_dir': temp_dir, 'theme': theme,
                          'h2_purity_col': h2_purity_cols[0], 'o2_purity_col': o2_purity_cols[0],
                          'h2_in_o2_col': h2_in_o2_cols[0]}
            })
        
        # 效率分析
        efficiency_cols = [col for col in df.columns if 'efficiency' in col.lower() or '效率' in col.lower()]
        if efficiency_cols and current_cols:
            chart_tasks.append({
                'func': create_efficiency_chart,
                'params': {'df': df, 'temp_dir': temp_dir, 'theme': theme,
                          'efficiency_col': efficiency_cols[0], 'current_col': current_cols[0]}
            })
    
    elif test_type == "动态响应测试":
        # 动态响应特性
        if current_cols and voltage_cols and "Timestamp" in df.columns:
            chart_tasks.append({
                'func': create_dynamic_response_chart,
                'params': {'df': df, 'temp_dir': temp_dir, 'theme': theme,
                          'current_col': current_cols[0], 'voltage_col': voltage_cols[0]}
            })
    
    elif test_type == "长时间运行测试":
        # 效率衰减分析
        efficiency_cols = [col for col in df.columns if 'efficiency' in col.lower() or '效率' in col.lower()]
        if efficiency_cols and "Timestamp" in df.columns:
            chart_tasks.append({
                'func': create_efficiency_trend_chart,
                'params': {'df': df, 'temp_dir': temp_dir, 'theme': theme,
                          'efficiency_col': efficiency_cols[0]}
            })
        
        # 产氢量分析
        if h2_flow_cols and "Timestamp" in df.columns:
            chart_tasks.append({
                'func': create_h2_production_chart,
                'params': {'df': df, 'temp_dir': temp_dir, 'theme': theme,
                          'h2_flow_col': h2_flow_cols[0]}
            })
    
    elif test_type == "启动与边界测试":
        # 启动过程分析
        if current_cols and voltage_cols and "Timestamp" in df.columns:
            chart_tasks.append({
                'func': create_startup_process_chart,
                'params': {'df': df, 'temp_dir': temp_dir, 'theme': theme,
                          'current_col': current_cols[0], 'voltage_col': voltage_cols[0]}
            })
    
    elif test_type == "安全测试":
        # 安全监控图表
        if h2_pressure_cols and o2_pressure_cols and "Timestamp" in df.columns:
            chart_tasks.append({
                'func': create_safety_monitor_chart,
                'params': {'df': df, 'temp_dir': temp_dir, 'theme': theme,
                          'h2_press_col': h2_pressure_cols[0], 'o2_press_col': o2_pressure_cols[0]}
            })
        
        h2_in_o2_cols = [col for col in df.columns if 'h2' in col.lower() and 'o2' in col.lower() and 'ppm' in col.lower()]
        if h2_in_o2_cols and "Timestamp" in df.columns:
            chart_tasks.append({
                'func': create_h2_in_o2_chart,
                'params': {'df': df, 'temp_dir': temp_dir, 'theme': theme,
                          'h2_in_o2_col': h2_in_o2_cols[0]}
            })
    
    # 使用多线程并行生成图表
    with concurrent.futures.ThreadPoolExecutor() as executor:
        futures = [executor.submit(generate_chart_parallel, (task['func'], task['params'])) for task in chart_tasks]
        for future in concurrent.futures.as_completed(futures):
            try:
                result = future.result()
                if result:
                    charts_info.append(result)
            except Exception as e:
                st.warning(f"图表生成失败: {str(e)}")
    
    return charts_info

# 各个图表生成函数
def create_voltage_current_chart(df, temp_dir, theme, current_col, voltage_col):
    """创建电压电流特性图表"""
    valid_data = df[[current_col, voltage_col]].dropna()
    if len(valid_data) == 0:
        return None
        
    fig = px.scatter(valid_data, x=current_col, y=voltage_col, 
                    title="电压-电流特性曲线", template=theme,
                    labels={current_col: f"{current_col} (A)", voltage_col: f"{voltage_col} (V)"})
    chart_path = os.path.join(temp_dir, "voltage_current.png")
    fig.write_image(chart_path, width=600, height=400, scale=1.5)
    return {"title": "电压-电流特性曲线", "path": chart_path}

def create_voltage_time_chart(df, temp_dir, theme, voltage_col):
    """创建电压时间变化图表"""
    valid_data = df[["Timestamp", voltage_col]].dropna()
    if len(valid_data) == 0:
        return None
        
    fig = px.line(valid_data, x="Timestamp", y=voltage_col,
                 title="电压随时间变化", template=theme,
                 labels={"Timestamp": "时间", voltage_col: f"{voltage_col} (V)"})
    chart_path = os.path.join(temp_dir, "voltage_time.png")
    fig.write_image(chart_path, width=600, height=400, scale=1.5)
    return {"title": "电压随时间变化", "path": chart_path}

def create_current_time_chart(df, temp_dir, theme, current_col):
    """创建电流时间变化图表"""
    valid_data = df[["Timestamp", current_col]].dropna()
    if len(valid_data) == 0:
        return None
        
    fig = px.line(valid_data, x="Timestamp", y=current_col,
                 title="电流随时间变化", template=theme,
                 labels={"Timestamp": "时间", current_col: f"{current_col} (A)"})
    chart_path = os.path.join(temp_dir, "current_time.png")
    fig.write_image(chart_path, width=600, height=400, scale=1.5)
    return {"title": "电流随时间变化", "path": chart_path}

def create_pressure_diff_chart(df, temp_dir, theme, h2_press_col, o2_press_col):
    """创建压力差图表"""
    valid_data = df[["Timestamp", h2_press_col, o2_press_col]].dropna()
    if len(valid_data) == 0:
        return None
        
    df_temp = valid_data.copy()
    df_temp["Pressure_Diff_bar"] = df_temp[h2_press_col] - df_temp[o2_press_col]
    
    fig = px.line(df_temp, x="Timestamp", y="Pressure_Diff_bar",
                 title="氢氧压力差随时间变化", template=theme,
                 labels={"Timestamp": "时间", "Pressure_Diff_bar": "氢氧压力差 (bar)"})
    # 添加警戒线 - 修改为新的警戒值和危险值
    fig.add_hline(y=25, line_dash="dash", line_color="orange",
                 annotation_text="警戒值(25bar)")
    fig.add_hline(y=-0.2, line_dash="dash", line_color="orange",
                 annotation_text="警戒值(-0.2bar)")
    fig.add_hline(y=30, line_dash="dash", line_color="red",
                 annotation_text="危险值(30bar)")
    fig.add_hline(y=-0.5, line_dash="dash", line_color="red",
                 annotation_text="危险值(-0.5bar)")
    
    chart_path = os.path.join(temp_dir, "pressure_diff.png")
    fig.write_image(chart_path, width=600, height=400, scale=1.5)
    return {"title": "氢氧压力差分析", "path": chart_path}

def create_gas_flow_chart(df, temp_dir, theme, h2_flow_col, o2_flow_col):
    """创建气体流量图表"""
    valid_data = df[["Timestamp", h2_flow_col, o2_flow_col]].dropna()
    if len(valid_data) == 0:
        return None
        
    fig = make_subplots(specs=[[{"secondary_y": False}]])
    fig.add_trace(go.Scatter(x=valid_data["Timestamp"], y=valid_data[h2_flow_col], 
                            name="氢气流量", line=dict(color='blue')))
    fig.add_trace(go.Scatter(x=valid_data["Timestamp"], y=valid_data[o2_flow_col], 
                            name="氧气流量", line=dict(color='red')))
    fig.update_layout(title="氢气氧气流量随时间变化", template=theme,
                     xaxis_title="时间", yaxis_title="流量 (Nm³/h)")
    
    chart_path = os.path.join(temp_dir, "gas_flow.png")
    fig.write_image(chart_path, width=600, height=400, scale=1.5)
    return {"title": "气体流量分析", "path": chart_path}

def create_gas_purity_chart(df, temp_dir, theme, h2_purity_col, o2_purity_col, h2_in_o2_col):
    """创建气体纯度图表"""
    valid_data = df[["Timestamp", h2_purity_col, o2_purity_col, h2_in_o2_col]].dropna()
    if len(valid_data) == 0:
        return None
        
    fig = make_subplots(rows=3, cols=1, 
                       subplot_titles=("氢气纯度", "氧气纯度", "氧中氢含量"))
    
    # 氢气纯度 - 修改最低标准为99.7%
    fig.add_trace(go.Scatter(x=valid_data["Timestamp"], y=valid_data[h2_purity_col], 
                            name="氢气纯度"), row=1, col=1)
    fig.add_hline(y=99.7, line_dash="dash", line_color="red", 
                 annotation_text="最低标准(99.7%)", row=1, col=1)
    
    # 氧气纯度 - 修改最低标准为99.2%
    fig.add_trace(go.Scatter(x=valid_data["Timestamp"], y=valid_data[o2_purity_col], 
                            name="氧气纯度"), row=2, col=1)
    fig.add_hline(y=99.2, line_dash="dash", line_color="red", 
                 annotation_text="最低标准(99.2%)", row=2, col=1)
    
    # 氧中氢含量 - 修改警戒值为15000ppm
    fig.add_trace(go.Scatter(x=valid_data["Timestamp"], y=valid_data[h2_in_o2_col], 
                            name="氧中氢含量"), row=3, col=1)
    fig.add_hline(y=15000, line_dash="dash", line_color="orange", 
                 annotation_text="警戒值(15000ppm)", row=3, col=1)
    fig.add_hline(y=20000, line_dash="dash", line_color="red", 
                 annotation_text="停机值(20000ppm)", row=3, col=1)
    
    fig.update_layout(height=600, showlegend=False, template=theme,
                     xaxis3_title="时间", yaxis_title="纯度 (%)", yaxis3_title="氧中氢含量 (ppm)")
    
    chart_path = os.path.join(temp_dir, "gas_purity.png")
    fig.write_image(chart_path, width=600, height=600, scale=1.5)
    return {"title": "气体纯度分析", "path": chart_path}

def create_efficiency_chart(df, temp_dir, theme, efficiency_col, current_col):
    """创建效率图表"""
    valid_data = df[[current_col, efficiency_col]].dropna()
    if len(valid_data) == 0:
        return None
        
    fig = px.scatter(valid_data, x=current_col, y=efficiency_col, 
                    title="电流-效率关系图", template=theme,
                    labels={current_col: f"{current_col} (A)", efficiency_col: f"{efficiency_col} (%)"})
    chart_path = os.path.join(temp_dir, "efficiency.png")
    fig.write_image(chart_path, width=600, height=400, scale=1.5)
    return {"title": "效率分析", "path": chart_path}

def create_efficiency_trend_chart(df, temp_dir, theme, efficiency_col):
    """创建效率趋势图表"""
    valid_data = df[["Timestamp", efficiency_col]].dropna()
    if len(valid_data) == 0:
        return None
        
    fig = px.line(valid_data, x="Timestamp", y=efficiency_col,
                 title="系统效率随时间变化", template=theme,
                 labels={"Timestamp": "时间", efficiency_col: f"{efficiency_col} (%)"})
    chart_path = os.path.join(temp_dir, "efficiency_trend.png")
    fig.write_image(chart_path, width=600, height=400, scale=1.5)
    return {"title": "效率趋势分析", "path": chart_path}

def create_h2_production_chart(df, temp_dir, theme, h2_flow_col):
    """创建产氢量图表"""
    valid_data = df[["Timestamp", h2_flow_col]].dropna()
    if len(valid_data) == 0:
        return None
        
    fig = px.line(valid_data, x="Timestamp", y=h2_flow_col,
                 title="产氢量随时间变化", template=theme,
                 labels={"Timestamp": "时间", h2_flow_col: f"{h2_flow_col} (Nm³/h)"})
    chart_path = os.path.join(temp_dir, "h2_production.png")
    fig.write_image(chart_path, width=600, height=400, scale=1.5)
    return {"title": "产氢量分析", "path": chart_path}

def create_dynamic_response_chart(df, temp_dir, theme, current_col, voltage_col):
    """创建动态响应图表"""
    valid_data = df[["Timestamp", current_col, voltage_col]].dropna()
    if len(valid_data) == 0:
        return None
        
    fig = make_subplots(rows=2, cols=1, subplot_titles=("电压响应", "电流响应"))
    
    fig.add_trace(go.Scatter(x=valid_data["Timestamp"], y=valid_data[voltage_col], 
                            name="电压"), row=1, col=1)
    fig.add_trace(go.Scatter(x=valid_data["Timestamp"], y=valid_data[current_col], 
                            name="电流"), row=2, col=1)
    
    fig.update_layout(height=600, title="动态响应特性", template=theme,
                     xaxis_title="时间", xaxis2_title="时间",
                     yaxis_title="电压 (V)", yaxis2_title="电流 (A)")
    
    chart_path = os.path.join(temp_dir, "dynamic_response.png")
    fig.write_image(chart_path, width=600, height=600, scale=1.5)
    return {"title": "动态响应分析", "path": chart_path}

def create_startup_process_chart(df, temp_dir, theme, current_col, voltage_col):
    """创建启动过程图表"""
    valid_data = df[["Timestamp", current_col, voltage_col]].dropna()
    if len(valid_data) == 0:
        return None
        
    fig = px.line(valid_data, x="Timestamp", y=[current_col, voltage_col],
                 title="启动过程电流电压变化", template=theme,
                 labels={"Timestamp": "时间", "value": "值"})
    chart_path = os.path.join(temp_dir, "startup_process.png")
    fig.write_image(chart_path, width=600, height=400, scale=1.5)
    return {"title": "启动过程分析", "path": chart_path}

def create_safety_monitor_chart(df, temp_dir, theme, h2_press_col, o2_press_col):
    """创建安全监控图表"""
    valid_data = df[["Timestamp", h2_press_col, o2_press_col]].dropna()
    if len(valid_data) == 0:
        return None
        
    df_temp = valid_data.copy()
    df_temp["Pressure_Diff_bar"] = df_temp[h2_press_col] - df_temp[o2_press_col]
    
    fig = px.line(df_temp, x="Timestamp", y="Pressure_Diff_bar",
                 title="氢氧压力差安全监控", template=theme,
                 labels={"Timestamp": "时间", "Pressure_Diff_bar": "氢氧压力差 (bar)"})
    # 添加警戒线 - 修改为新的警戒值和危险值
    fig.add_hline(y=25, line_dash="dash", line_color="orange",
                 annotation_text="警戒值(25bar)")
    fig.add_hline(y=-0.2, line_dash="dash", line_color="orange",
                 annotation_text="警戒值(-0.2bar)")
    fig.add_hline(y=30, line_dash="dash", line_color="red",
                 annotation_text="危险值(30bar)")
    fig.add_hline(y=-0.5, line_dash="dash", line_color="red",
                 annotation_text="危险值(-0.5bar)")
    
    chart_path = os.path.join(temp_dir, "safety_monitor.png")
    fig.write_image(chart_path, width=600, height=400, scale=1.5)
    return {"title": "安全监控分析", "path": chart_path}

def create_h2_in_o2_chart(df, temp_dir, theme, h2_in_o2_col):
    """创建氧中氢含量图表"""
    valid_data = df[["Timestamp", h2_in_o2_col]].dropna()
    if len(valid_data) == 0:
        return None
        
    fig = px.line(valid_data, x="Timestamp", y=h2_in_o2_col,
                 title="氧中氢含量安全监控", template=theme,
                 labels={"Timestamp": "时间", h2_in_o2_col: f"{h2_in_o2_col} (ppm)"})
    # 修改警戒值为15000ppm
    fig.add_hline(y=15000, line_dash="dash", line_color="orange",
                 annotation_text="警戒值(15000ppm)")
    fig.add_hline(y=20000, line_dash="dash", line_color="red",
                 annotation_text="停机值(20000ppm)")
    
    chart_path = os.path.join(temp_dir, "h2_in_o2.png")
    fig.write_image(chart_path, width=600, height=400, scale=1.5)
    return {"title": "氧中氢含量分析", "path": chart_path}

# 完整报告生成函数 - 优化版
def generate_comprehensive_report_fast(df, test_type, theme):
    """使用ReportLab快速生成完整分析报告"""
    try:
        # 在函数内部重新定义列名变量
        power_cols = [col for col in df.columns if 'power' in col.lower() or '功率' in col.lower()]
        h2_flow_cols = [col for col in df.columns if 'h2' in col.lower() and 'flow' in col.lower()]
        h2_purity_cols = [col for col in df.columns if 'h2' in col.lower() and 'purity' in col.lower()]
        voltage_cols = [col for col in df.columns if 'voltage' in col.lower() or '电压' in col.lower()]
        current_cols = [col for col in df.columns if 'current' in col.lower() or '电流' in col.lower()]
        h2_pressure_cols = [col for col in df.columns if 'h2' in col.lower() and 'pressure' in col.lower()]
        o2_pressure_cols = [col for col in df.columns if 'o2' in col.lower() and 'pressure' in col.lower()]
        o2_flow_cols = [col for col in df.columns if 'o2' in col.lower() and 'flow' in col.lower()]
        efficiency_cols = [col for col in df.columns if 'efficiency' in col.lower() or '效率' in col.lower()]
        h2_in_o2_cols = [col for col in df.columns if 'h2' in col.lower() and 'o2' in col.lower() and 'ppm' in col.lower()]
        temp_out_cols = [col for col in df.columns if 'temp' in col.lower() and 'out' in col.lower()]
        
        # 创建临时目录
        with tempfile.TemporaryDirectory() as temp_dir:
            # 生成图表
            charts_info = generate_charts_for_pdf_fast(df, test_type, temp_dir, theme)
            
            # 创建PDF文档
            pdf_filename = os.path.join(temp_dir, f"report_{test_type}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
            
            # 创建PDF文档
            doc = SimpleDocTemplate(pdf_filename, pagesize=A4,
                                    rightMargin=72, leftMargin=72,
                                    topMargin=72, bottomMargin=18)
            
            # 内容容器
            story = []
            
            # 定义样式
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontName='SimHei' if has_chinese_font else 'Helvetica-Bold',
                fontSize=18,
                spaceAfter=30,
                alignment=1  # 居中
            )
       
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontName='SimHei' if has_chinese_font else 'Helvetica-Bold',
                fontSize=14,
                spaceAfter=12,
                textColor=HexColor('#0E4C92')
            )
            
            normal_style = ParagraphStyle(
                'CustomNormal',
                parent=styles['BodyText'],
                fontName='SimSun' if has_chinese_font else 'Helvetica',
                fontSize=10,
                spaceAfter=6
            )
            
            # 添加标题
            title = Paragraph(f"AEM电解槽{test_type}分析报告", title_style)
            story.append(title)
            story.append(Spacer(1, 12))
            
            # 添加测试信息
            story.append(Paragraph("测试信息", heading_style))
            story.append(Spacer(1, 6))
            
            info_data = [
                ["测试类型:", test_type],
                ["时间范围:", f"{df['Timestamp'].min()} 至 {df['Timestamp'].max()}"],
                ["数据点数:", str(len(df))],
                ["生成时间:", f"{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"]
            ]
            
            info_table = Table(info_data, colWidths=[1.5*inch, 4*inch])
            info_table.setStyle(TableStyle([
                ('FONT', (0, 0), (-1, -1), 'SimSun' if has_chinese_font else 'Helvetica', 10),
                ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            
            story.append(info_table)
            story.append(Spacer(1, 12))
            
            # 添加数据统计信息
            story.append(Paragraph("数据统计", heading_style))
            story.append(Spacer(1, 6))
            
            # 选择关键数值列进行统计
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            stats_data = [["参数", "平均值", "标准差", "最小值", "最大值"]]
            
            for col in numeric_cols[:8]:  # 只显示前8个关键参数
                stats_data.append([
                    col,
                    f"{df[col].mean():.2f}",
                    f"{df[col].std():.2f}",
                    f"{df[col].min():.2f}",
                    f"{df[col].max():.2f}"
                ])
            
            stats_table = Table(stats_data, colWidths=[1.5*inch, 1*inch, 1*inch, 1*inch, 1*inch])
            stats_table.setStyle(TableStyle([
                ('FONT', (0, 0), (-1, -1), 'SimSun' if has_chinese_font else 'Helvetica', 8),
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'SimHei' if has_chinese_font else 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(stats_table)
            story.append(Spacer(1, 12))
            
            # 添加性能指标
            story.append(Paragraph("性能指标", heading_style))
            story.append(Spacer(1, 6))
            
            metrics_data = []
            
            # 计算一些基本性能指标
            if power_cols and h2_flow_cols:
                power_col = power_cols[0]
                h2_flow_col = h2_flow_cols[0]
                valid_data = df[[power_col, h2_flow_col]].dropna()
                if len(valid_data) > 0:
                    dc_consumption = valid_data[power_col] / valid_data[h2_flow_col]
                    metrics_data.append(["平均直流电耗", f"{dc_consumption.mean():.2f} kWh/Nm³"])
            
            if h2_purity_cols:
                h2_purity_col = h2_purity_cols[0]
                valid_data = df[[h2_purity_col]].dropna()
                if len(valid_data) > 0:
                    metrics_data.append(["平均氢气纯度", f"{valid_data[h2_purity_col].mean():.2f}%"])
            
            if voltage_cols:
                volt_col = voltage_cols[0]
                valid_data = df[[volt_col]].dropna()
                if len(valid_data) > 0:
                    metrics_data.append(["平均电压", f"{valid_data[volt_col].mean():.2f} V"])
            
            if current_cols:
                curr_col = current_cols[0]
                valid_data = df[[curr_col]].dropna()
                if len(valid_data) > 0:
                    metrics_data.append(["平均电流", f"{valid_data[curr_col].mean():.2f} A"])
            
            # 氢氧压力差统计
            if h2_pressure_cols and o2_pressure_cols:
                h2_press_col = h2_pressure_cols[0]
                o2_press_col = o2_pressure_cols[0]
                valid_data = df[[h2_press_col, o2_press_col]].dropna()
                if len(valid_data) > 0:
                    pressure_diff = valid_data[h2_press_col] - valid_data[o2_press_col]
                    metrics_data.append(["平均氢氧压力差", f"{pressure_diff.mean():.3f} bar"])
                    metrics_data.append(["最大氢氧压力差", f"{pressure_diff.max():.3f} bar"])
            
            # 气体流量统计
            if h2_flow_cols:
                h2_flow_col = h2_flow_cols[0]
                valid_data = df[[h2_flow_col]].dropna()
                if len(valid_data) > 0:
                    metrics_data.append(["平均氢气流量", f"{valid_data[h2_flow_col].mean():.3f} Nm³/h"])
            
            if o2_flow_cols:
                o2_flow_col = o2_flow_cols[0]
                valid_data = df[[o2_flow_col]].dropna()
                if len(valid_data) > 0:
                    metrics_data.append(["平均氧气流量", f"{valid_data[o2_flow_col].mean():.3f} Nm³/h"])
            
            if metrics_data:
                metrics_table = Table(metrics_data, colWidths=[2*inch, 2*inch])
                metrics_table.setStyle(TableStyle([
                    ('FONT', (0, 0), (-1, -1), 'SimSun' if has_chinese_font else 'Helvetica', 10),
                    ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                    ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ]))
                
                story.append(metrics_table)
                story.append(Spacer(1, 12))
            
            # 添加数据质量信息
            story.append(Paragraph("数据质量评估", heading_style))
            story.append(Spacer(1, 6))
            
            quality_data = []
            
            # 检查缺失值
            missing_values = df.isnull().sum().sum()
            quality_data.append(["缺失值数量", str(missing_values)])
            
            # 检查重复值
            duplicates = df.duplicated().sum()
            quality_data.append(["重复行数", str(duplicates)])
            
            # 检查异常值
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            outlier_count = 0
            for col in numeric_cols:
                if df[col].count() > 0:  # 确保列有数据
                    col_mean = df[col].mean()
                    col_std = df[col].std()
                    if col_std > 0:  # 避免除零错误
                        outliers = df[(df[col] < col_mean - 3*col_std) | (df[col] > col_mean + 3*col_std)]
                        outlier_count += len(outliers)
            
            quality_data.append(["潜在异常值", str(outlier_count)])
            
            quality_table = Table(quality_data, colWidths=[2*inch, 2*inch])
            quality_table.setStyle(TableStyle([
                ('FONT', (0, 0), (-1, -1), 'SimSun' if has_chinese_font else 'Helvetica', 10),
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            
            story.append(quality_table)
            story.append(Spacer(1, 12))
            
            # 添加图表到报告
            if charts_info:
                story.append(Paragraph("数据分析图表", heading_style))
                story.append(Spacer(1, 6))
                
                for chart_info in charts_info:
                    story.append(Paragraph(chart_info["title"], heading_style))
                    story.append(Spacer(1, 6))
                    
                    try:
                        img = Image(chart_info["path"], width=6*inch, height=4.5*inch)
                        story.append(img)
                        story.append(Spacer(1, 12))
                    except:
                        story.append(Paragraph("图表加载失败", normal_style))
                        story.append(Spacer(1, 12))
            
            # 生成PDF
            doc.build(story)
            
            # 读取生成的PDF文件
            with open(pdf_filename, 'rb') as f:
                pdf_data = f.read()
            
            return pdf_data, pdf_filename
    
    except Exception as e:
        st.error(f"生成PDF报告时出错: {str(e)}")
        # 返回一个简单的错误信息PDF
        buffer = io.BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        if has_chinese_font:
            c.setFont('SimHei', 12)
        else:
            c.setFont('Helvetica', 12)
        c.drawString(100, 750, "Error Generating Report")
        c.drawString(100, 730, f"Error: {str(e)}")
        c.save()
        
        pdf_data = buffer.getvalue()
        buffer.close()
        
        return pdf_data, "error_report.pdf"

# 主应用逻辑
def main():
    # 初始化session state
    if 'df' not in st.session_state:
        st.session_state.df = None
    if 'available_columns' not in st.session_state:
        st.session_state.available_columns = []
    
    # 加载数据
    df = load_data(uploaded_file, encoding_type, missing_data_handling, 
                  delimiter_type, date_format, time_column_options)
    
    # 更新session state
    if df is not None:
        st.session_state.df = df
        st.session_state.available_columns = df.columns.tolist()
    
    # 数据过滤
    if st.session_state.df is not None and filter_enabled and filter_column != "请选择":
        df = st.session_state.df
        df = df[(df[filter_column] >= min_val) & (df[filter_column] <= max_val)]
        st.success(f"已过滤数据，保留 {len(df)} 行")
    
    if df is not None:
        # 数据质量检查
        check_data_quality(df)
        
        # 根据测试类型创建可视化
        if test_type == "静态性能测试":
            create_static_test_visualizations(df, theme, chart_height)
        elif test_type == "动态响应测试":
            create_dynamic_test_visualizations(df, theme, chart_height)
        elif test_type == "长时间运行测试":
            create_endurance_test_visualizations(df, theme, chart_height)
        elif test_type == "启动与边界测试":
            create_startup_test_visualizations(df, theme, chart_height)
        elif test_type == "安全测试":
            create_safety_test_visualizations(df, theme, chart_height)
        else:
            st.info(f"{test_type}的可视化功能开发中")
        
        # 计算性能指标
        calculate_performance_metrics(df, test_type)
        
        # 数据导出选项
        st.header("📤 数据导出")
        export_format = st.selectbox("选择导出格式", ["CSV", "Excel", "JSON", "PDF报告", "所有测试类型PDF报告"])
        
        if st.button("生成报告", use_container_width=True):
            # 创建可下载的报告
            if export_format == "CSV":
                csv = df.to_csv(index=False)
                st.download_button(
                    label="下载CSV数据",
                    data=csv,
                    file_name=f"aem_test_data_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            elif export_format == "Excel":
                output = io.BytesIO()
                with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                    df.to_excel(writer, sheet_name='测试数据', index=False)
                
                st.download_button(
                    label="下载Excel数据",
                    data=output.getvalue(),
                    file_name=f"aem_test_data_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                    mime="application/vnd.ms-excel",
                    use_container_width=True
                )
            elif export_format == "JSON":
                json_data = df.to_json(orient='records', date_format='iso')
                st.download_button(
                    label="下载JSON数据",
                    data=json_data,
                    file_name=f"aem_test_data_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.json",
                    mime="application/json",
                    use_container_width=True
                )
            elif export_format == "PDF报告":
                # 生成PDF报告
                try:
                    with st.spinner("正在生成PDF报告，请稍候..."):
                        start_time = time.time()
                        pdf_report, pdf_filename = generate_comprehensive_report_fast(df, test_type, theme)
                        end_time = time.time()
                        st.success(f"PDF报告生成完成，耗时: {end_time - start_time:.2f}秒")
                    
                    st.download_button(
                        label="下载PDF报告",
                        data=pdf_report,
                        file_name=f"aem_{test_type}_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
                except Exception as e:
                    st.error(f"生成PDF报告时出错: {str(e)}")
                    st.info("请确保已安装必要的库: pip install reportlab kaleido")
            
            elif export_format == "所有测试类型PDF报告":
                # 为所有测试类型生成PDF报告
                try:
                    with st.spinner("正在为所有测试类型生成PDF报告，请稍候..."):
                        test_types = ["静态性能测试", "动态响应测试", "长时间运行测试", "启动与边界测试", "安全测试"]
                        pdf_files = {}
                        
                        for t_type in test_types:
                            pdf_report, pdf_filename = generate_comprehensive_report_fast(df, t_type, theme)
                            pdf_files[t_type] = (pdf_report, pdf_filename)
                        
                        # 创建ZIP文件
                        zip_buffer = io.BytesIO()
                        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                            for t_type, (pdf_data, pdf_filename) in pdf_files.items():
                                zip_file.writestr(f"aem_{t_type}_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.pdf", pdf_data)
                        
                        zip_buffer.seek(0)
                        
                        st.success("所有测试类型PDF报告生成完成！")
                        
                        st.download_button(
                            label="下载所有PDF报告(ZIP)",
                            data=zip_buffer.getvalue(),
                            file_name=f"aem_all_reports_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.zip",
                            mime="application/zip",
                            use_container_width=True
                        )
                except Exception as e:
                    st.error(f"生成PDF报告时出错: {str(e)}")
                    st.info("请确保已安装必要的库: pip install reportlab kaleido")

if __name__ == "__main__":
    main()