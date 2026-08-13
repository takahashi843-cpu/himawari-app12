import streamlit as st
import pandas as pd
import numpy as np

# ページ設定（スマホ表示に最適化するためレスポンス設計）
st.set_page_config(
    page_title="攻めと守りの家計バランスシミュレーター",
    page_icon="🛡️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# カスタムCSSでスマホ用のスタイリッシュなデザインに調整
st.markdown("""
<style>
    /* 通常表示時の追加スタイル */
    .print-only {
        display: none;
    }
    
    /* 印刷時のスタイル定義 */
    @media print {
        /* no-printクラスが付与された印刷用UIやボタンなどを完全に印刷非表示に */
        .no-print,
        .no-print * {
            display: none !important;
        }
        /* 入力フォーム、ボタン、ヘッダー、余計なUIをすべて非表示に */
        div[data-testid="stSidebar"],
        div[data-testid="stHeader"],
        .stTabs,
        .stButton,
        .stLinkButton,
        div[class*="stSlider"],
        div[class*="stSelectbox"],
        div[class*="stNumberInput"],
        div[class*="stTextArea"],
        iframe,
        footer,
        header,
        hr {
            display: none !important;
        }
        
        /* 印刷対象のメインエリアを最大幅に */
        .main .block-container {
            max-width: 100% !important;
            padding: 0 !important;
            margin: 0 !important;
        }
        
        /* カードを印刷に最適化（背景白、シャドウなし、枠線あり、改ページ防止） */
        .card, .card-nisa, .card-danger {
            border: 1px solid #2F5496 !important;
            box-shadow: none !important;
            background-color: #ffffff !important;
            page-break-inside: avoid !important;
            margin-bottom: 12px !important;
            padding: 12px !important;
        }
        .card-nisa {
            border-left: 5px solid #2E7D32 !important;
            border-top: 1px solid #2E7D32 !important;
            border-right: 1px solid #2E7D32 !important;
            border-bottom: 1px solid #2E7D32 !important;
        }
        .card-danger {
            border-left: 5px solid #C62828 !important;
            border-top: 1px solid #C62828 !important;
            border-right: 1px solid #C62828 !important;
            border-bottom: 1px solid #C62828 !important;
            background-color: #ffffff !important;
        }
        
        /* 印刷時のみ表示する要素 */
        .print-only {
            display: block !important;
        }
        
        /* 印刷時のフォントサイズ調整 */
        .highlight, .highlight-nisa, .highlight-danger {
            font-size: 20px !important;
        }
        body {
            color: #000000 !important;
            background-color: #ffffff !important;
        }
    }
</style>
<style>
    .main {
        background-color: #fcfcfc;
    }
    h1, h2, h3 {
        color: #2F5496 !important;
        font-family: 'Helvetica Neue', Arial, sans-serif;
    }
    .stButton>button {
        background-color: #2F5496;
        color: white;
        border-radius: 8px;
        width: 100%;
        height: 50px;
        font-size: 18px;
        font-weight: bold;
        border: none;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        transition: all 0.3s;
    }
    .stButton>button:hover {
        background-color: #1F3864;
        transform: translateY(-2px);
    }
    .card {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        border-left: 5px solid #2F5496;
        margin-bottom: 20px;
    }
    .card-nisa {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        border-left: 5px solid #2E7D32;
        margin-bottom: 20px;
    }
    .card-danger {
        background-color: #fff8f8;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        border-left: 5px solid #C62828;
        margin-bottom: 20px;
    }
    .highlight {
        font-size: 24px;
        font-weight: bold;
        color: #2F5496;
    }
    .highlight-nisa {
        font-size: 24px;
        font-weight: bold;
        color: #2E7D32;
    }
    .highlight-danger {
        font-size: 24px;
        font-weight: bold;
        color: #C62828;
    }
</style>
""", unsafe_allow_html=True)

# アプリヘッダー
st.title("🛡️ 攻めと守りの家計シミュレーター")
st.markdown("---")

# 印刷モードの切り替えを最上部に配置（印刷時は完全に非表示になるようにno-printクラスを付与）
st.markdown('<div class="no-print">', unsafe_allow_html=True)
st.markdown("### 📄 画面表示・印刷設定")
col_print_mode, col_print_btn = st.columns([2, 1])
with col_print_mode:
    print_mode = st.checkbox("📄 印刷用レイアウト（A4縦・報告書仕様）で表示する", value=False, help="チェックを入れると、スライダーや入力フォームが非表示になり、印刷やPDF保存に最適な美しい報告書レイアウトになります。")
with col_print_btn:
    # 印刷実行ボタン（ブラウザの印刷ダイアログを起動するJSを埋め込み）
    if st.button("🖨️ 印刷 / PDF保存を実行"):
        # ブラウザの印刷ダイアログを起動するためのJavaScriptを埋め込み
        # iframe外の親ウィンドウのprintを起動するため parent.window.printを使用
        st.markdown("<script>window.focus(); window.print();</script>", unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

st.markdown("##### 2026年改正保険業法「ロ方式」対応準拠")
st.write("国の保障（遺族年金・傷病手当金）、共働き配偶者収入、将来のお子様の教育資金、そして「住まいの条件（一戸建て・マンション・賃貸）」による住宅ローン免除（団信）まで完全に考慮した、最高峰の家計シミュレーターです。")


# 印刷用レイアウトモードがONの場合、画面上でもスライダーや設定用の枠を非表示にして、A4報告書仕様のヘッダーを表示する
if print_mode:
    st.markdown("""
    <style>
        /* 画面上でも入力フォームや不要なUIを非表示にする */
        div[data-testid="stSidebar"],
        .stTabs [data-testid="stTabBar"],
        div[class*="stSlider"],
        div[class*="stSelectbox"],
        div[class*="stNumberInput"],
        div[class*="stTextArea"],
        .stTabs .stButton,
        .stTabs .stLinkButton,
        hr {
            display: none !important;
        }
        .main .block-container {
            max-width: 800px !important; /* A4幅にフィットさせる */
            padding-top: 20px !important;
            padding-bottom: 20px !important;
        }
        /* 印刷用のフォーマルヘッダーを画面上に表示 */
        .report-header {
            text-align: center;
            margin-bottom: 30px;
            border-bottom: 3px double #2F5496;
            padding-bottom: 10px;
        }
        .report-header h1 {
            color: #2F5496 !important;
            font-size: 28px !important;
            margin-bottom: 5px !important;
        }
        .report-meta {
            display: flex;
            justify-content: space-between;
            font-size: 14px;
            color: #555;
            margin-bottom: 20px;
        }
        .conditions-box {
            background-color: #f8fafc;
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            padding: 15px;
            margin-bottom: 25px;
        }
        .conditions-box h4 {
            color: #2F5496 !important;
            margin-top: 0 !important;
            margin-bottom: 10px !important;
            border-bottom: 1px solid #cbd5e1;
            padding-bottom: 5px;
        }
        .conditions-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 10px;
            font-size: 14px;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # 印刷モード専用の美しい報告書ヘッダー
    st.markdown("""
    <div class="report-header">
        <h1>🛡️ 攻めと守りの家計バランス診断 報告書</h1>
        <p>〜 国の社会保障との「引き算」によるライフプラン最適化シミュレーション 〜</p>
    </div>
    """, unsafe_allow_html=True)

# タブ設計
tab1, tab2 = st.tabs(["🛡️ 万が一の引き算（遺族年金）", "🤕 働けなくなった時の引き算（傷病手当）"])

with tab1:
    st.write("### STEP 1：ご家族情報・ご意向の入力")
    
    col1, col2 = st.columns(2)
    with col1:
        age_owner = st.number_input("世帯主の現在の年齢（歳）", min_value=18, max_value=60, value=32, step=1, key="owner_age_t1")
        child_count = st.number_input("お子様の人数（人）", min_value=1, max_value=5, value=2, step=1, key="child_count_t1")
        child_age = st.number_input("一番下のお子様の現在の年齢（才）", min_value=0, max_value=18, value=2, step=1, key="child_age_t1")
    with col2:
        job_type = st.selectbox("世帯主の働き方", ["会社員・公務員（厚生年金）", "自営業・フリーランス（国民年金のみ）"], key="job_type_t1")
        annual_income = st.slider("現在の世帯主の年収（万円）", min_value=200, max_value=1500, value=500, step=50, key="income_t1")
        
        # 共働き・配偶者収入設定
        partner_job = st.selectbox("配偶者様の働き方", ["専業主婦・主夫（収入なし）", "パート・アルバイト", "会社員・公務員フルタイム", "自営業"], key="partner_job_t1")
        if partner_job == "専業主婦・主夫（収入なし）":
            partner_income = 0
        elif partner_job == "パート・アルバイト":
            partner_income = st.slider("配偶者様の年収（万円）", min_value=50, max_value=150, value=100, step=10, key="partner_income_p")
        else:
            partner_income = st.slider("配偶者様の年収（万円）", min_value=150, max_value=1000, value=300, step=50, key="partner_income_f")

    st.write("---")
    st.write("### STEP 2：【進路別】将来の教育プランシミュレーション")
    st.write("お子様1人あたりの進路プランを選択してください。末子年齢に基づき、これから進学時に発生する将来教育資金を自動算出します。")
    
    col_edu1, col_edu2 = st.columns(2)
    with col_edu1:
        course_kinder = st.selectbox("幼稚園（3年間）", ["公立（約55万円）", "私立（約105万円）"], index=0)
        course_elem = st.selectbox("小学校（6年間）", ["公立（約200万円）", "私立（約1,100万円）"], index=0)
        course_junior = st.selectbox("中学校（3年間）", ["公立（約160万円）", "私立（約470万円）"], index=0)
    with col_edu2:
        course_high = st.selectbox("高校（3年間）", ["公立（約180万円）", "私立（約310万円）"], index=0)
        course_univ = st.selectbox("大学（4年間）", ["国公立大学（約250万円）", "私立文系大学（約410万円）", "私立理系大学（約550万円）"], index=0)

    # 1年間あたりの教育費マスタ
    kinder_annual = 550000 / 3 if "公立" in course_kinder else 1050000 / 3
    elem_annual = 2000000 / 6 if "公立" in course_elem else 11000000 / 6
    junior_annual = 1600000 / 3 if "公立" in course_junior else 4700000 / 3
    high_annual = 1800000 / 3 if "公立" in course_high else 3100000 / 3
    
    if "国公立" in course_univ:
        univ_annual = 2500000 / 4
    elif "私立文系" in course_univ:
        univ_annual = 4100000 / 4
    else:
        univ_annual = 5500000 / 4

    # 年齢連動計算アルゴリズム
    def calc_future_education_cost(age):
        cost = 0
        if age < 3:
            cost += (kinder_annual * 3)
        elif 3 <= age < 6:
            cost += (kinder_annual * (6 - age))
            
        if age < 6:
            cost += (elem_annual * 6)
        elif 6 <= age < 12:
            cost += (elem_annual * (12 - age))
            
        if age < 12:
            cost += (junior_annual * 3)
        elif 12 <= age < 15:
            cost += (junior_annual * (15 - age))
            
        if age < 15:
            cost += (high_annual * 3)
        elif 15 <= age < 18:
            cost += (high_annual * (18 - age))
            
        if age < 18:
            cost += (univ_annual * 4)
        elif 18 <= age < 22:
            cost += (univ_annual * (22 - age))
            
        return cost

    future_edu_cost_per_child = calc_future_education_cost(child_age)
    total_future_edu_cost = round(future_edu_cost_per_child * child_count)

    st.write("---")
    st.write("### STEP 3：【新連動】住まいの条件・収支の入力")
    st.write("現在の住居費、および万が一の際に「団信（団体信用生命保険）」等でローンがどう返済されるかを考慮した住居費の引き算です。")
    
    col_housing1, col_housing2 = st.columns(2)
    with col_housing1:
        house_type = st.selectbox("住まいのタイプ", ["持ち家（一戸建て）", "持ち家（分譲マンション）", "賃貸（アパート・マンション）"], index=1, key="house_type_t1")
        current_housing_cost = st.slider("現在の住居費（月々のローン・家賃：円）", min_value=0, max_value=300000, value=100000, step=5000, key="current_house_cost_t1")
    with col_housing2:
        living_cost_ex_housing = st.slider("万が一の際、住居費以外に必要な基本生活費（円）", min_value=50000, max_value=500000, value=180000, step=5000, key="living_cost_ex_housing_t1")
        current_premium = st.slider("現在の毎月の生命保険料（円）", min_value=0, max_value=100000, value=15000, step=1000, key="premium_t1")

    col_savings1, col_savings2 = st.columns(2)
    with col_savings1:
        savings_deduction = st.slider("万が一の際、現在の貯蓄から補填できる月額（円）", min_value=0, max_value=300000, value=30000, step=5000, key="savings_t1")
    with col_savings2:
        nisa_premium = st.slider("現在の毎月のNISA積立額（円）", min_value=0, max_value=200000, value=30000, step=5000, key="nisa_t1")
        
    st.write("##### 📈 新NISAの運用シミュレーション設定")
    col_nisa1, col_nisa2 = st.columns(2)
    with col_nisa1:
        nisa_rate = st.slider("想定運用利回り（年利・%）", min_value=1.0, max_value=10.0, value=4.0, step=0.5, key="nisa_rate_t1")
    with col_nisa2:
        st.info("💡 NISAの想定利回りを1.0%〜10.0%の間でその場でお客様と一緒に変更し、複利の運用予測を提示できます。")

    # 万が一の際の継続住居費計算（団信自動引き算）
    if house_type == "持ち家（一戸建て）":
        future_housing_cost = 0  # 団信でローン完済、住居費は基本0円
        housing_explanation = "👉 団体信用生命保険（団信）によりローンは全額免除（0円）となります。※固定資産税や修繕維持費は住居費以外の基本生活費に含まれます。"
    elif house_type == "持ち家（分譲マンション）":
        future_housing_cost = 30000  # 団信でローン完済、管理費・積立金等の維持費として一律3万円
        housing_explanation = "👉 団信によりローンは全額免除となりますが、マンション特有の「管理費・修繕積立金・駐車場代」等の維持実費として月々30,000円が継続発生すると仮定します。"
    else:
        future_housing_cost = current_housing_cost  # 賃貸は家賃継続
        housing_explanation = f"👉 ご遺族のみになっても現在の家賃（月額 {current_housing_cost:,.0f} 円）がそのまま継続発生します。※もし安い部屋へ引っ越す場合は、スライダーの家賃設定を調整してください。"

    # 万が一のご家族の合計必要生活費
    needed_living_cost = future_housing_cost + living_cost_ex_housing

    # 配偶者の手取り月収計算（共働き考慮）
    partner_takehome_monthly = round((partner_income * 10000 * 0.8) / 12)

    # 18歳までの必要年数
    years_to_support = max(18 - child_age, 1)

    # 遺族年金の自動計算
    if child_count == 1:
        base_pension_monthly = 88000
    elif child_count == 2:
        base_pension_monthly = 108000
    else:
        base_pension_monthly = 108000 + (child_count - 2) * 6600

    if "会社員" in job_type:
        kosei_pension_monthly = (annual_income * 10000 * 0.005481 * 25 * 0.75) / 12
        pension_monthly = round(base_pension_monthly + kosei_pension_monthly)
    else:
        pension_monthly = base_pension_monthly

    # 万が一の月々の生活費不足額の算出（究極の引き算）
    net_shortfall_monthly = needed_living_cost - pension_monthly - partner_takehome_monthly - savings_deduction
    if net_shortfall_monthly < 0:
        net_shortfall_monthly = 0

    total_living_needed_coverage = net_shortfall_monthly * 12 * years_to_support
    ultimate_needed_coverage = total_living_needed_coverage + total_future_edu_cost

    # 保険見直し想定
    new_premium = 4000
    floating_money = current_premium - new_premium
    if floating_money < 0:
        floating_money = 0

    # 新NISA積立複利計算（可変利回り）
    total_monthly_nisa = nisa_premium + floating_money
    
    def calc_future_value(monthly, rate, years):
        if rate == 0:
            return monthly * 12 * years
        r_monthly = rate / 12
        n_months = years * 12
        return monthly * ((1 + r_monthly)**n_months - 1) / r_monthly

    fv_base_only = calc_future_value(nisa_premium, nisa_rate / 100.0, years_to_support)
    fv_total = calc_future_value(total_monthly_nisa, nisa_rate / 100.0, years_to_support)
    nisa_diff = fv_total - fv_base_only

    st.write("---")
    st.write("### STEP 4：診断結果")
    
    # 印刷モードのときのみ、選択されている条件の概要を美しい表（グリッド）で結果の上に表示する
    if print_mode:
        st.markdown(f"""
        <div class="conditions-box">
            <h4>📋 ご相談者様のご家族構成・診断前提条件</h4>
            <div class="conditions-grid">
                <div><b>■ 世帯主様のご年齢：</b> {age_owner}歳（{job_type}）</div>
                <div><b>■ 世帯主様の現在年収：</b> {annual_income:,}万円</div>
                <div><b>■ お子様の人数：</b> {child_count}人（一番下のお子様： {child_age}才）</div>
                <div><b>■ 配偶者様の働き方：</b> {partner_job} （年収： {partner_income:,}万円）</div>
                <div><b>■ 住まいの条件：</b> {house_type} （現在住居費： {current_housing_cost:,}円/月）</div>
                <div><b>■ 万が一の継続住居費：</b> {future_housing_cost:,}円/月 （※団信適用考慮後）</div>
                <div><b>■ 住居費以外の生活費：</b> {living_cost_ex_housing:,}円/月</div>
                <div><b>■ 現在の毎月の保険料：</b> {current_premium:,}円/月</div>
                <div><b>■ 現在のNISA積立額：</b> {nisa_premium:,}円/月</div>
                <div><b>■ NISA想定運用利回り：</b> 年利 {nisa_rate:.1f}%</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # 1. 住居と生活費の引き算（土台）
    st.markdown(f"""
    <div class="card">
        <h4>① 万が一の際のご家族の「住居費」と「生活費の土台」</h4>
        <p><b>🏠 お選びいただいた住居タイプ： {house_type}</b><br>
        {housing_explanation}</p>
        <p><b>🏢 国からの遺族年金（お子様 {child_count} 人）：</b><br>
        およそ <span class="highlight">月額 {pension_monthly:,.0f} 円</span> が末子が18歳になるまで毎月確実に支給されます。</p>
        {"<p><b>🙋 共働きによる配偶者様の手取り月収：</b><br>およそ <span class='highlight'>月額 " + f"{partner_takehome_monthly:,.0f}" + " 円</span> （配偶者年収 " + str(partner_income) + " 万円）が家計の支えとして継続されます。</p>" if partner_income > 0 else "<p>※現在は専業主婦・主夫のため、配偶者様の現在の継続収入はありません。</p>"}
    </div>
    """, unsafe_allow_html=True)

    # 2. 教育プラン
    st.markdown(f"""
    <div class="card-nisa">
        <h4>② お子様（{child_count}人）にこれから将来かかる「進路別教育費総額」</h4>
        <p>選択された進路コースに基づき、一番下のお子様が18歳（大学進学）になるまでに、これから発生する教育費用の合計はおよそ <span class=\"highlight-nisa\">約 {total_future_edu_cost:,.0f} 円</span> です。<br>
        <small>【選択コース：幼稚園 {course_kinder} ➡ 小学校 {course_elem} ➡ 中学校 {course_junior} ➡ 高校 {course_high} ➡ 大学 {course_univ}】</small></p>
    </div>
    """, unsafe_allow_html=True)

    # 3. 本当の必要保障額
    st.markdown(f"""
    <div class="card-danger">
        <h4>③ 運命の「引き算」と本当に必要な保障</h4>
        <p>万が一の際のご家族の生活費（住居費 {future_housing_cost:,.0f} 円 ＋ 基本生活費 {living_cost_ex_housing:,.0f} 円 ＝ 合計 {needed_living_cost:,.0f} 円）から、国の年金（{pension_monthly:,.0f} 円）、配偶者様の継続収入（{partner_takehome_monthly:,.0f} 円）、貯蓄からの補填（{savings_deduction:,.0f} 円）を引き算すると…<br>
        生活費としての不足額は、わずか <span class="highlight-danger">月額 {net_shortfall_monthly:,.0f} 円</span> まで小さく抑えられます！</p>
        <p>この生活費不足の総額（{total_living_needed_coverage:,.0f} 円）に、将来の進学教育資金（{total_future_edu_cost:,.0f} 円）を加えた、<br>
        <b>〇〇様ご家庭が生命保険で本当に遺すべき「究極の必要保障総額」は、 <span class="highlight-danger">{ultimate_needed_coverage:,.0f} 円</span></b> となります！</p>
    </div>
    """, unsafe_allow_html=True)

    # 4. 保険見直しによるNISA加速効果
    st.markdown(f"""
    <div class="card-nisa">
        <h4>④ 保険の見直しによる「新NISA」の加速効果</h4>
        <p>本当に必要な分（{ultimate_needed_coverage:,.0f} 円）だけをカバーする安い保険（収入保障保険：月額約 {new_premium:,.0f} 円想定）にスマートに見直すと…<br>
        今より毎月 <span class="highlight-nisa">約 {floating_money:,.0f} 円</span> のお財布のゆとり（投資余力）が生まれます！</p>
        <p>この浮いたお金をすべて「新NISA」に上乗せして、お子様が18歳になるまで積立運用（年利{nisa_rate}%想定）した場合：<br>
        上乗せをしない場合と比べて、お子様の進学時には <b>投資元本が約 {floating_money * 12 * years_to_support:,.0f} 円</b> 多く積み上がり、<br>
        将来の積立総額（予測）は、なんと <span class="highlight-nisa">約 {nisa_diff:,.0f} 円も多く増える</span> ことになります！</p>
    </div>
    """, unsafe_allow_html=True)

    # 可視化グラフ
    st.write(f"##### 📊 18歳時点の新NISA資産予測（年利{nisa_rate}%想定）")
    chart_data = pd.DataFrame(
        [fv_base_only, fv_total],
        index=["現在の積立のみ（追加なし）", "保険を見直して積立を上乗せした場合"],
        columns=["積立資産予測（円）"]
    )
    st.bar_chart(chart_data)

    st.write("---")
    st.write("### STEP 5：公式ホームページ相談・予約")
    
    # 診断結果をコピーして公式HPお問合せにペーストするスマートな導線
    result_text = f"""【攻めと守りの家計バランス診断結果】
■世帯主様のご年齢：{age_owner}歳（{job_type}）
■お子様の人数：{child_count}人（一番下のお子様のご年齢：{child_age}歳）
■住まい：{house_type}（現在住居費：{current_housing_cost:,.0f}円 ➡ 万が一の継続住居費：{future_housing_cost:,.0f}円）
■配偶者様の働き方：{partner_job}（年収：{partner_income}万円）
■国の遺族年金：月額 約{pension_monthly:,.0f}円
■配偶者様手取り収入：月額 約{partner_takehome_monthly:,.0f}円
■将来発生する進路別教育資金総額：約{total_future_edu_cost:,.0f}円
■本当に不足する生活費：月額 約{net_shortfall_monthly:,.0f}円
■本当に必要な保障総額（究極 of 必要保障額）：約{ultimate_needed_coverage:,.0f}円
■保険見直しで生まれる投資余力：月額 約{floating_money:,.0f}円
■新NISA想定利回り：年利 {nisa_rate}%
■18歳時点のNISA上乗せ効果：約{nisa_diff:,.0f}円

この結果をもとに、具体的な家計改善プラン（SOMPOひまわり生命の一社専属プラン等）の相談を希望します。"""

    # ユーザーがスライダーを動かした際、テキストエリアの中身が最新の計算結果に100%確実に同期・リセットされるよう、動的なkeyを設定します（Streamlitの挙動制限への対策）
    dynamic_key = f"textarea_t1_{age_owner}_{child_count}_{child_age}_{job_type}_{annual_income}_{partner_job}_{partner_income}_{house_type}_{current_housing_cost}_{living_cost_ex_housing}_{needed_living_cost}_{current_premium}_{nisa_premium}_{nisa_rate}"
    st.text_area("📋 お問合せフォーム送信用 診断結果テキスト（コピーして お問合せフォームに貼り付けてください）", value=result_text, height=220, key=dynamic_key)
    
    st.markdown("""
    <div style="background-color: #E8F5E9; padding: 15px; border-radius: 8px; border: 1px solid #C8E6C9; text-align: center; margin-bottom: 20px;">
        <p style="color: #2E7D32; font-weight: bold; margin-bottom: 5px;">🏢 公式ホームページで予約相談</p>
        <p style="font-size: 14px; color: #333; margin-bottom: 10px;">上記の診断結果をコピーして、以下のボタンから当店公式ホームページ お問合せフォームのに送っていただくと、３0分のオンライン・対面無料相談（ライフプラン個別診断）の予約枠を優先確保いたします！</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.link_button("🏢 当店の公式ホームページお問合せに結果を送って相談する", "https://seisompo-agent.com/contact-us/", key="link_button_t1")


with tab2:
    st.write("### STEP 1：働けなくなった際（休職）の基本情報入力")
    
    col_sick1, col_sick2 = st.columns(2)
    with col_sick1:
        sick_job = st.selectbox("世帯主の現在の働き方", ["会社員・公務員（健康保険加入）", "個人事業主・自営業（国民健康保険加入）"], key="sick_job_t2")
        sick_partner_job = st.selectbox("配偶者様の現在の状況", ["配偶者様は働いていない（専業主婦・主夫）", "配偶者様は働いている（共働き）"], key="partner_status_t2")
    with col_sick2:
        sick_salary_monthly = st.slider("現在の毎月の給与（総支給額・万円）", min_value=15, max_value=100, value=35, step=1, key="salary_t2")
        if sick_partner_job == "配偶者様は働いている（共働き）":
            sick_partner_income_monthly = st.slider("配偶者様の現在の毎月の手取り月収（万円）", min_value=5, max_value=80, value=20, step=1, key="partner_income_t2")
        else:
            sick_partner_income_monthly = 0

    # 傷病手当金ロジック
    if "会社員" in sick_job:
        sick_allowance_raw = (sick_salary_monthly * 10000 * 2 / 3)
        sick_allowance_real = (sick_salary_monthly * 10000 * 0.8) # 実質8割効果
        has_allowance = True
    else:
        sick_allowance_raw = 0
        sick_allowance_real = 0
        has_allowance = False

    st.write("---")
    st.write("### STEP 2：医療費と必要生活費の入力")
    
    col_sick3, col_sick4 = st.columns(2)
    with col_sick3:
        sick_living_cost = st.slider("休職中、毎月どうしても必要な最低生活費（円）", min_value=100000, max_value=600000, value=250000, step=10000)
    with col_sick4:
        sick_savings = st.slider("病気などで休職中、現在の貯蓄から取り崩せる月額（円）", min_value=0, max_value=300000, value=30000, step=5000)

    # 不足額（配偶者手取りも考慮）
    sick_partner_income_monthly_yen = sick_partner_income_monthly * 10000
    sick_shortfall = sick_living_cost - sick_allowance_real - sick_partner_income_monthly_yen - sick_savings
    if sick_shortfall < 0:
        sick_shortfall = 0

    st.write("---")
    st.write("### STEP 3：働けなくなった時の診断結果")
    
    # 印刷モードのときのみ、選択されている条件の概要を美しい表（グリッド）で結果の上に表示する
    if print_mode:
        partner_status_label = "専業主婦・主夫" if sick_partner_job == "配偶者様は働いていない（専業主婦・主夫）" else f"共働き（配偶者手取り： {sick_partner_income_monthly:,}万円/月）"
        st.markdown(f"""
        <div class="conditions-box">
            <h4>📋 ご相談者様のご家族構成・就業不能時の診断前提条件</h4>
            <div class="conditions-grid">
                <div><b>■ 世帯主様の現在の働き方：</b> {sick_job}</div>
                <div><b>■ 世帯主様の手取り月給（額面）：</b> {sick_salary_monthly:,}万円/月</div>
                <div><b>■ 配偶者様の現在の状況：</b> {partner_status_label}</div>
                <div><b>■ 休職中の最低必要生活費：</b> {sick_living_cost:,}円/月</div>
                <div><b>■ 休職中の貯蓄からの補填：</b> {sick_savings:,}円/月</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    if has_allowance:
        st.markdown(f"""
        <div class="card">
            <h4>① 国（健康保険）から支給される「傷病手当金」</h4>
            <p>もし病気やケガで長期間お仕事を休んだ場合、国から毎月 <span class="highlight">約 {sick_allowance_raw:,.0f} 円</span>（額面の3分の2）が支給されます。</p>
            <p><b>💡 ここが一番大切なプロの視点：</b><br>
            この傷病手当金は<b>「税金（所得税・住民税）が完全に非課税」</b>であり、休んでいる間の<b>「毎月の社会保険料も免除」</b>されます。<br>
            そのため、実質の手取りベースでは、休業前の手取りの約8割にあたる <b>毎月約 {sick_allowance_real:,.0f} 円</b> が手元に残ることになります。<br>
            <small>※最長で1年6ヶ月（1年半）もの間、確実に国から支給され続けます。日本の会社員の守りは非常に強力です。</small></p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div class="card-danger">
            <h4>② 休職中の「引き算」と本当に必要な就業不能保障</h4>
            <p>休業中の必要生活費（月額 {sick_living_cost:,.0f} 円）から、国の手厚い傷病手当金（{sick_allowance_real:,.0f} 円）と、奥様の手取り収入（{sick_partner_income_monthly_yen:,.0f} 円）、現在の貯蓄補填（{sick_savings:,.0f} 円）をすべて引き算すると…<br>
            1年半以内に発生する本当の不足額は、わずか <span class="highlight-danger">月額 {sick_shortfall:,.0f} 円</span> となります！</p>
            <p><b>🛡️ 民間保険（就業不能保険）の賢い選び方：</b><br>
            1. 1年半以内の生活費については、この月々の不足額 <b>{sick_shortfall:,.0f} 円</b> のみ（または数ヶ月分の生活貯蓄）を用意すれば安心です。<br>
            2. 民間の高い就業不能保険で本格的に備えるべきは、「1年半を超えても万が一仕事に戻れないほど重度な障害が残ってしまった場合」のリスクのみとなります。<br>
            <small>※「働けなくなったらすぐ無収入になるから、月々何十万円も出る高い保険に入らなきゃ」という不安に煽られた契約は一切不要です。</small></p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="card-danger">
            <h4>⚠️ 個人事業主・フリーランスの方の生活防衛リスク</h4>
            <p>大変重要な事実として、個人事業主の方が加入する「国民健康保険」には、<b>傷病手当金が原則ありません（支給額 0円）。</b></p>
            <p>つまり、病気やケガでお仕事を休まれた瞬間から、国の保障は「0円」となり、ご家族の必要生活費（月額 {sick_living_cost:,.0f} 円）が、そのままダイレクトに家計への大打撃となります。<br>
            自営業者の方こそ、民間生保の「就業不能保険（月々15万〜20万円支給タイプ）」や「医療保険・医療費用特約」によるセーフティネットの構築が最優先課題となります。</p>
        </div>
        """, unsafe_allow_html=True)

    # まとめのアドバイス
    st.info("💡 会社員であれば1年半の傷病手当金があり、さらに共働きの収入があれば、医療・就業不能保険は最低限に抑えられます。その浮いた保険料を新NISAに回すことこそ、最も賢い家計の防衛策になります！")
