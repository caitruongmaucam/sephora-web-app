import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud
import numpy as np

# --- 1. PREMIUM GEMINI-STYLE UI CONFIGURATION ---
st.set_page_config(
    page_title="Sephora Product Analytics",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Session State for Seamless Interactive Navigation
if 'menu' not in st.session_state:
    st.session_state.menu = "🏠 Executive Dashboard"
if 'active_plot' not in st.session_state:
    st.session_state.active_plot = "Plot 1: Top 10 Brands with the Most Products"

# Custom CSS for Premium Rounded Glassmorphism & Sephora Palette
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    .stApp {
        background-color: #FAFAFB;
    }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: #FFF0F3 !important;
        border-right: 1px solid #F8D7DA;
    }
    
    /* Premium card design */
    .premium-card {
        background: #FFFFFF;
        padding: 24px;
        border-radius: 24px;
        box-shadow: 0 10px 30px rgba(233, 30, 99, 0.03);
        border: 1px solid rgba(244, 143, 177, 0.15);
        margin-bottom: 24px;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    
    .premium-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 15px 35px rgba(233, 30, 99, 0.06);
    }
    
    /* Highlight color headers */
    .main-title {
        background: linear-gradient(90deg, #E91E63 0%, #B71C1C 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 2.8rem !important;
        margin-bottom: 10px;
    }
    
    .sub-title {
        color: #880E4F;
        font-weight: 600;
        font-size: 1.2rem;
        margin-bottom: 30px;
    }
    
    .badge {
        background-color: #FFF0F3;
        color: #E91E63;
        padding: 6px 16px;
        border-radius: 50px;
        font-weight: 600;
        font-size: 0.85rem;
        display: inline-block;
        margin-bottom: 12px;
        border: 1px solid #F8D7DA;
    }
    
    /* Custom stats widgets */
    .stat-box {
        text-align: center;
        padding: 20px;
        background: #FFFFFF;
        border-radius: 20px;
        border: 1px solid rgba(244, 143, 177, 0.1);
        box-shadow: 0 8px 20px rgba(0,0,0,0.02);
    }
    
    .stat-val {
        font-size: 2rem;
        font-weight: 700;
        color: #E91E63;
    }
    
    .stat-lbl {
        font-size: 0.85rem;
        color: #616161;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* Rounded buttons and inputs */
    div[data-baseweb="select"] {
        border-radius: 12px !important;
    }
    
    /* Elegant button override */
    .stButton>button {
        border-radius: 12px !important;
        background-color: #E91E63 !important;
        color: white !important;
        border: none !important;
        padding: 8px 16px !important;
        transition: background-color 0.2s ease;
    }
    .stButton>button:hover {
        background-color: #B71C1C !important;
    }
    </style>
    """, unsafe_allow_html=True)

# --- 2. THE BRAND PURE PINK-TO-RED GRADIENT PALETTE FROM REPORT ---
SEPHORA_COLORS = ["#F48FB1", "#F06292", "#EC407A", "#E91E63", "#EF5350", "#E53935", "#B71C1C"]

# --- 3. LOAD DATA AND PREPROCESS ---
@st.cache_data
def load_data():
    df = pd.read_csv("sephora_website_dataset.csv")
    # Clean numeric columns to ensure plotting accuracy
    df['price'] = pd.to_numeric(df['price'], errors='coerce')
    df['rating'] = pd.to_numeric(df['rating'], errors='coerce')
    df['love'] = pd.to_numeric(df['love'], errors='coerce')
    # Fill missing values for plot safety
    df['rating'] = df['rating'].fillna(df['rating'].median())
    df['love'] = df['love'].fillna(df['love'].median())
    df['price'] = df['price'].fillna(df['price'].median())
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"⚠️ Error loading dataset. Please make sure 'sephora_website_dataset.csv' is in the same folder as app.py. Details: {e}")
    st.stop()

# --- 4. SIDEBAR NAVIGATION ---
st.sidebar.markdown("<div style='text-align: center; padding: 10px 0;'><h2 style='color: #E91E63; font-weight: 800; margin-bottom: 0;'>SEPHORA</h2><p style='color: #880E4F; font-size: 0.8rem; letter-spacing: 2px;'>DATA HUB</p></div>", unsafe_allow_html=True)
st.sidebar.markdown("<hr style='margin: 10px 0; border-color: #F8D7DA;'>", unsafe_allow_html=True)

# Link selection to session state to enable homepage-to-plot jumps
selected_menu = st.sidebar.radio(
    "Navigation System",
    ["🏠 Executive Dashboard", "📊 Interactive Plots 1-10", "🧬 Brand Analytics", "👥 Research Team"],
    key="navigation_radio"
)
# Sync session state with radio choice
st.session_state.menu = selected_menu

# --- 5. EXECUTIVES & DATA SUMMARY PAGE ---
if st.session_state.menu == "🏠 Executive Dashboard":
    st.markdown("<h1 class='main-title'>Sephora Interactive Analytics Hub</h1>", unsafe_allow_html=True)
    st.markdown("<p class='sub-title'>Vietnamese-German University • Business Administration & Finance Project</p>", unsafe_allow_html=True)
    
    # Grid of Metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""<div class='stat-box'><div class='stat-val'>{df.shape[0]:,}</div><div class='stat-lbl'>Total Products</div></div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""<div class='stat-box'><div class='stat-val'>{df['brand'].nunique()}</div><div class='stat-lbl'>Unique Brands</div></div>""", unsafe_allow_html=True)
    with col3:
        st.markdown(f"""<div class='stat-box'><div class='stat-val'>${df['price'].mean():.2f}</div><div class='stat-lbl'>Average Price</div></div>""", unsafe_allow_html=True)
    with col4:
        st.markdown(f"""<div class='stat-box'><div class='stat-val'>{df['category'].nunique()}</div><div class='stat-lbl'>Categories</div></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class='premium-card'>
        <h3>🌟 Executive Introduction</h3>
        <p>In the highly competitive beauty and skincare industry, Sephora stands as a global titan. This enterprise-grade interactive web dashboard translates complex data from thousands of beauty products on Sephora's platform into highly structured, actionable strategic insights.</p>
        <p>By exploring variables like <b>Brand</b>, <b>Price</b>, <b>Rating</b>, <b>Love Counts</b>, and <b>Ingredients</b>, this dashboard maps customer preference structures and pricing strategies to empower data-driven decisions.</p>
    </div>
    """, unsafe_allow_html=True)

    # Dynamic Quick-Navigation Cards Section
    st.markdown("### 🧭 Interactive Graph Quick Links")
    st.markdown("<p style='color: #616161; font-size: 0.9rem;'>Click any button below to instantly jump to the corresponding dynamic chart page.</p>", unsafe_allow_html=True)
    
    # Grid of Buttons
    grid_col1, grid_col2 = st.columns(2)
    with grid_col1:
        st.markdown("<div class='premium-card'><strong>Plot 1: Brand Market Variety</strong><br><small>Analysis of Sephora's private labels and third-party competitors.</small></div>", unsafe_allow_html=True)
        if st.button("Explore Brand Volume 📊", key="link_p1"):
            st.session_state.menu = "📊 Interactive Plots 1-10"
            st.session_state.active_plot = "Plot 1: Top 10 Brands with the Most Products"
            st.rerun()
            
        st.markdown("<div class='premium-card'><strong>Plot 3: Assortment Mix</strong><br><small>Visualizing composition percentage of top product categories.</small></div>", unsafe_allow_html=True)
        if st.button("Explore Category Share 🍰", key="link_p3"):
            st.session_state.menu = "📊 Interactive Plots 1-10"
            st.session_state.active_plot = "Plot 3: Distribution of Top 7 Categories"
            st.rerun()
            
        st.markdown("<div class='premium-card'><strong>Plot 5: Median Category Pricing</strong><br><small>Radar visualization mapping prices across categories.</small></div>", unsafe_allow_html=True)
        if st.button("Explore Radar Map 🕸️", key="link_p5"):
            st.session_state.menu = "📊 Interactive Plots 1-10"
            st.session_state.active_plot = "Plot 5: Radar Chart of Median Price across Top Categories"
            st.rerun()

        st.markdown("<div class='premium-card'><strong>Plot 7: Customer Rating & Love</strong><br><small>Correlating user star ratings with favorite count thresholds.</small></div>", unsafe_allow_html=True)
        if st.button("Explore Rating vs Love 💖", key="link_p7"):
            st.session_state.menu = "📊 Interactive Plots 1-10"
            st.session_state.active_plot = "Plot 7: Customer Sentiment vs Love Metrics (Scatter)"
            st.rerun()

        st.markdown("<div class='premium-card'><strong>Plot 9: Distribution of Ratings</strong><br><small>Frequency analysis of customer star scores.</small></div>", unsafe_allow_html=True)
        if st.button("Explore Stars Spread ⭐", key="link_p9"):
            st.session_state.menu = "📊 Interactive Plots 1-10"
            st.session_state.active_plot = "Plot 9: Distribution of Product Ratings"
            st.rerun()

    with grid_col2:
        st.markdown("<div class='premium-card'><strong>Plot 2: Price Point Densities</strong><br><small>Continuous density architecture of beauty product pricing ranges.</small></div>", unsafe_allow_html=True)
        if st.button("Explore Price Density 🏷️", key="link_p2"):
            st.session_state.menu = "📊 Interactive Plots 1-10"
            st.session_state.active_plot = "Plot 2: Price Density Distribution"
            st.rerun()

        st.markdown("<div class='premium-card'><strong>Plot 4: Love Count vs Price</strong><br><small>Scatter chart analyzing interaction between price tags and consumer likes.</small></div>", unsafe_allow_html=True)
        if st.button("Explore Love & Price 📈", key="link_p4"):
            st.session_state.menu = "📊 Interactive Plots 1-10"
            st.session_state.active_plot = "Plot 4: Scatter plot of Price and Love count"
            st.rerun()

        st.markdown("<div class='premium-card'><strong>Plot 6: Price & Rating</strong><br><small>Manually computed OLS line representing price-satisfaction scales.</small></div>", unsafe_allow_html=True)
        if st.button("Explore Satisfaction Scale 🧪", key="link_p6"):
            st.session_state.menu = "📊 Interactive Plots 1-10"
            st.session_state.active_plot = "Plot 6: Average Price & Star Ratings Correlation"
            st.rerun()

        st.markdown("<div class='premium-card'><strong>Plot 8: Interactive Correlation Matrix</strong><br><small>Continuous correlation heatmap mapping numeric variables.</small></div>", unsafe_allow_html=True)
        if st.button("Explore Correlations 🌡️", key="link_p8"):
            st.session_state.menu = "📊 Interactive Plots 1-10"
            st.session_state.active_plot = "Plot 8: Interactive Correlation Heatmap"
            st.rerun()

        st.markdown("<div class='premium-card'><strong>Plot 10: Ingredient Semantics Cloud</strong><br><small>Sephora-styled word frequency of chemical raw materials.</small></div>", unsafe_allow_html=True)
        if st.button("Explore Ingredients ☁️", key="link_p10"):
            st.session_state.menu = "📊 Interactive Plots 1-10"
            st.session_state.active_plot = "Plot 10: Ingredients Word Frequency Cloud"
            st.rerun()

    st.markdown("<br><hr>", unsafe_allow_html=True)
    st.markdown("### 📊 Interactive Data Table Preview")
    rows = st.slider("Select how many records to preview:", min_value=5, max_value=100, value=10)
    st.dataframe(df.head(rows), use_container_width=True)

# --- 6. INTERACTIVE PLOTS 1-10 PAGE ---
elif st.session_state.menu == "📊 Interactive Plots 1-10":
    st.markdown("<h1 class='main-title'>Analytical Visualizations</h1>", unsafe_allow_html=True)
    st.markdown("<p class='sub-title'>Explore 10 comprehensive visualization plots matching the analytical reports.</p>", unsafe_allow_html=True)
    
    plot_list = [
        "Plot 1: Top 10 Brands with the Most Products",
        "Plot 2: Price Density Distribution",
        "Plot 3: Distribution of Top 7 Categories",
        "Plot 4: Scatter plot of Price and Love count",
        "Plot 5: Radar Chart of Median Price across Top Categories",
        "Plot 6: Average Price & Star Ratings Correlation",
        "Plot 7: Customer Sentiment vs Love Metrics (Scatter)",
        "Plot 8: Interactive Correlation Heatmap",
        "Plot 9: Distribution of Product Ratings",
        "Plot 10: Ingredients Word Frequency Cloud"
    ]

    # Dynamically find index to retain user selection when navigating from dashboard
    try:
        default_index = plot_list.index(st.session_state.active_plot)
    except ValueError:
        default_index = 0

    plot_num = st.selectbox(
        "Choose an analytical plot to inspect:",
        plot_list,
        index=default_index,
        key="plot_selectbox"
    )
    # Sync selected selectbox item to session state
    st.session_state.active_plot = plot_num

    # -------------------------------------------------------------
    # PLOT 1: TOP 10 BRANDS WITH THE MOST PRODUCTS
    # -------------------------------------------------------------
    if "Plot 1" in plot_num:
        st.markdown("<span class='badge'>PLOT 1</span>", unsafe_allow_html=True)
        st.subheader("Top 10 Brands with the Most Products")
        
        top_n = st.slider("Select Number of Top Brands:", 5, 20, 10)
        brand_data = df['brand'].value_counts().head(top_n).reset_index()
        brand_data.columns = ['Brand', 'Product Count']
        brand_data = brand_data.sort_values('Product Count', ascending=True)
        
        fig = px.bar(
            brand_data, 
            x='Product Count', 
            y='Brand', 
            orientation='h',
            color='Product Count',
            color_continuous_scale=SEPHORA_COLORS,
            template="simple_white"
        )
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_family="Plus Jakarta Sans",
            bargap=0.2
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("""
        <div class='premium-card'>
            <h4>📝 Analytical Insight & Description</h4>
            <p>Based on the chart above, <b>SEPHORA COLLECTION</b> has the highest number of products with nearly 500 products (which is double compared to Clinique in second place). Following is Clinique, tarte, and Dior respectively.</p>
            <p>Sephora uses private labels as a powerful tool to boost margins and build customer loyalty. Offering private labels reduces dependency on suppliers, increases shelf control, and increases profit margins.</p>
        </div>
        """, unsafe_allow_html=True)

    # -------------------------------------------------------------
    # PLOT 2: PRICE DENSITY DISTRIBUTION
    # -------------------------------------------------------------
    elif "Plot 2" in plot_num:
        st.markdown("<span class='badge'>PLOT 2</span>", unsafe_allow_html=True)
        st.subheader("Price Density Distribution")
        
        max_price = st.slider("Filter price range limit ($):", 50, 500, 200, step=10)
        filtered_df = df[df['price'] <= max_price]
        
        fig = px.histogram(
            filtered_df, 
            x="price", 
            marginal="box",
            nbins=50,
            color_discrete_sequence=[SEPHORA_COLORS[3]],
            opacity=0.85,
            template="simple_white"
        )
        fig.update_layout(
            xaxis_title="Price ($)",
            yaxis_title="Count of Products",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_family="Plus Jakarta Sans"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("""
        <div class='premium-card'>
            <h4>📝 Analytical Insight & Description</h4>
            <p>This chart indicates the density distribution of product prices. The majority of products are concentrated in the lower price range (under 50 USD), with a peak around 20 to 30 USD. As the price increases, the density of products drops significantly, illustrating a right-skewed distribution. </p>
            <p>This strategy allows Sephora to capture a massive customer base looking for affordable products while still offering high-end skincare and beauty alternatives to prestige shoppers.</p>
        </div>
        """, unsafe_allow_html=True)

    # -------------------------------------------------------------
    # PLOT 3: COMPOSITION OF TOP 7 CATEGORIES
    # -------------------------------------------------------------
    elif "Plot 3" in plot_num:
        st.markdown("<span class='badge'>PLOT 3</span>", unsafe_allow_html=True)
        st.subheader("Distribution of Top 7 Categories")
        
        top_cats = df['category'].value_counts().head(7).reset_index()
        top_cats.columns = ['Category', 'Product Count']
        
        fig = px.pie(
            top_cats, 
            values='Product Count', 
            names='Category', 
            hole=0.55,
            color_discrete_sequence=SEPHORA_COLORS,
            template="simple_white"
        )
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_family="Plus Jakarta Sans"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("""
        <div class='premium-card'>
            <h4>📝 Analytical Insight & Description</h4>
            <p>The donut chart shows the distribution of products across the top 7 categories. <b>Perfume</b> leads with 24.8%, followed closely by <b>Moisturizer</b> with 21.6% and <b>Face Serums</b> at 13.9%.</p>
            <p>This division emphasizes Sephora's strategic focus on high-engagement, daily beauty, and skincare routines. Skincare products are consumable and require regular replenishment, securing recurrent customer transactions.</p>
        </div>
        """, unsafe_allow_html=True)

    # -------------------------------------------------------------
    # PLOT 4: SCATTER PLOT OF PRICE AND LOVE COUNT (UPDATED DESIGN)
    # -------------------------------------------------------------
    elif "Plot 4" in plot_num:
        st.markdown("<span class='badge'>PLOT 4</span>", unsafe_allow_html=True)
        st.subheader("Scatter Plot of Price and Love Count")
        
        max_price_p4 = st.slider("Filter out products priced above ($):", 20, 500, 150, step=10)
        filtered_p4 = df[df['price'] <= max_price_p4]
        
        fig = px.scatter(
            filtered_p4, 
            x='price', 
            y='love',
            color='price',
            color_continuous_scale=SEPHORA_COLORS,
            hover_data=['brand', 'name'],
            opacity=0.7,
            template="simple_white"
        )
        fig.update_layout(
            xaxis_title="Price (USD)",
            yaxis_title="Love Count",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_family="Plus Jakarta Sans"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("""
        <div class='premium-card'>
            <h4>📝 Analytical Insight & Description</h4>
            <p><b>In terms of the relationship between Price and Love count:</b> We can see that the love count is concentrated in the price range from 0 to 100 USD. Especially in the price range from 10 to 50 USD, there are many products with high love counts. This proves that customers tend to love products that are affordable and have good quality.</p>
        </div>
        """, unsafe_allow_html=True)

    # -------------------------------------------------------------
    # PLOT 5: RADAR CHART OF MEDIAN PRICE ACROSS CATEGORIES (UPDATED DESIGN)
    # -------------------------------------------------------------
    elif "Plot 5" in plot_num:
        st.markdown("<span class='badge'>PLOT 5</span>", unsafe_allow_html=True)
        st.subheader("Radar Chart of Median Price across Top Categories")
        
        # Calculate median prices for top categories
        top_cats_list = df['category'].value_counts().head(8).index.tolist()
        median_prices = df[df['category'].isin(top_cats_list)].groupby('category')['price'].median().reindex(top_cats_list).reset_index()
        
        fig = go.Figure(data=go.Scatterpolar(
            r=median_prices['price'].tolist(),
            theta=median_prices['category'].tolist(),
            fill='toself',
            fillcolor='rgba(233, 30, 99, 0.2)',
            line=list(color='#E91E63', width=2),
            marker=dict(color='#B71C1C', size=8)
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(visible=True, showline=True, gridcolor='rgba(0,0,0,0.1)', linecolor='rgba(0,0,0,0.2)'),
                angularaxis=dict(gridcolor='rgba(0,0,0,0.1)', linecolor='rgba(0,0,0,0.2)')
            ),
            showlegend=False,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_family="Plus Jakarta Sans"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("""
        <div class='premium-card'>
            <h4>📝 Analytical Insight & Description</h4>
            <p>The radar chart illustrates the median prices across Sephora's top categories. Premium treatment categories such as <b>Face Serums</b> and <b>Perfumes</b> carry significantly higher median prices ($45 to $65) compared to routine personal care elements like lip care or bath items.</p>
            <p>This layout represents Sephora's price ladders. Small, travel-sized products invite low-risk experimentation, which ultimately channels shoppers towards high-margin investments in prestige skincare serums and perfumes.</p>
        </div>
        """, unsafe_allow_html=True)

    # -------------------------------------------------------------
    # PLOT 6: PRICE & STAR RATINGS CORRELATION (FIXED - STATSMODELS CRASH REMOVED)
    # -------------------------------------------------------------
    elif "Plot 6" in plot_num:
        st.markdown("<span class='badge'>PLOT 6</span>", unsafe_allow_html=True)
        st.subheader("Scatter Plot of Price and Rating")
        
        rating_df = df[(df['rating'] > 0) & (df['price'] > 0)].copy()
        sample_df = rating_df.sample(min(len(rating_df), 1200), random_state=42)
        
        # Safe Manual OLS regression computation (Guarantees zero-runtime crashes)
        x = sample_df['price'].values
        y = sample_df['rating'].values
        m, c = np.polyfit(x, y, 1)
        x_line = np.linspace(x.min(), x.max(), 100)
        y_line = m * x_line + c
        
        fig = go.Figure()
        # Add scatter traces
        fig.add_trace(go.Scatter(
            x=x, y=y,
            mode='markers',
            name='Beauty Products',
            marker=dict(color='#F06292', opacity=0.6, size=6),
            hovertext=sample_df['name']
        ))
        # Add manually computed line trace
        fig.add_trace(go.Scatter(
            x=x_line, y=y_line,
            mode='lines',
            name='OLS Linear Trendline',
            line=dict(color='#B71C1C', width=3)
        ))
        
        fig.update_layout(
            xaxis_title="Price (USD)",
            yaxis_title="Star Rating (1-5)",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_family="Plus Jakarta Sans",
            showlegend=True
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("""
        <div class='premium-card'>
            <h4>📝 Analytical Insight & Description</h4>
            <p><b>Regarding the correlation between Price and Rating:</b> Price and Rating have a very weak positive correlation (almost 0). In detail, most of the products have ratings from 3 to 5 stars, regardless of the price. There are also many products with high ratings in the low price range.</p>
        </div>
        """, unsafe_allow_html=True)

    # -------------------------------------------------------------
    # PLOT 7: RATING & LOVE COUNT (UPDATED DESIGN)
    # -------------------------------------------------------------
    elif "Plot 7" in plot_num:
        st.markdown("<span class='badge'>PLOT 7</span>", unsafe_allow_html=True)
        st.subheader("Scatter Plot of Rating and Love Count")
        
        sample_df7 = df[df['rating'] > 0].sample(min(len(df), 1500), random_state=42)
        
        fig = px.scatter(
            sample_df7, 
            x='rating', 
            y='love',
            color='rating',
            color_continuous_scale=SEPHORA_COLORS,
            template="simple_white",
            hover_data=['brand', 'name'],
            opacity=0.7
        )
        fig.update_layout(
            xaxis_title="Rating (Stars)",
            yaxis_title="Love Count",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_family="Plus Jakarta Sans"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("""
        <div class='premium-card'>
            <h4>📝 Analytical Insight & Description</h4>
            <p><b>About the correlation between Rating and Love count:</b> The love count is high in the rating range from 4 to 5 stars. This is reasonable because products with high ratings are favored by many customers. However, there are also many products with high ratings but low love counts.</p>
        </div>
        """, unsafe_allow_html=True)

    # -------------------------------------------------------------
    # PLOT 8: CORRELATION HEATMAP (UPDATED DESIGN)
    # -------------------------------------------------------------
    elif "Plot 8" in plot_num:
        st.markdown("<span class='badge'>PLOT 8</span>", unsafe_allow_html=True)
        st.subheader("Correlation Matrix Heatmap")
        
        corr_matrix = df[['price', 'rating', 'love']].corr()
        
        fig = px.imshow(
            corr_matrix,
            text_auto=".2f",
            color_continuous_scale=SEPHORA_COLORS,
            labels=dict(x="Variables", y="Variables", color="Correlation"),
            x=['price', 'rating', 'love'],
            y=['price', 'rating', 'love'],
            template="simple_white"
        )
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_family="Plus Jakarta Sans"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("""
        <div class='premium-card'>
            <h4>📝 Analytical Insight & Description</h4>
            <p><b>The correlation matrix of Price, Rating and Love count shows that:</b> There is a very weak correlation between these three variables. The correlation between Price and Rating is -0.02, which is negative but almost 0. The correlation between Price and Love count is 0.05, and between Rating and Love count is 0.09. These results prove that price does not affect the customer's satisfaction and interest.</p>
        </div>
        """, unsafe_allow_html=True)

    # -------------------------------------------------------------
    # PLOT 9: RATING DISTRIBUTION
    # -------------------------------------------------------------
    elif "Plot 9" in plot_num:
        st.markdown("<span class='badge'>PLOT 9</span>", unsafe_allow_html=True)
        st.subheader("Rating Distribution Frequencies")
        
        rating_counts = df[df['rating'] > 0]['rating'].value_counts().sort_index().reset_index()
        rating_counts.columns = ['Rating', 'Count of Products']
        
        fig = px.bar(
            rating_counts, 
            x='Rating',
            y='Count of Products',
            color='Count of Products',
            color_continuous_scale=SEPHORA_COLORS,
            template="simple_white"
        )
        fig.update_layout(
            xaxis_title="Rating (Stars)",
            yaxis_title="Count of products",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_family="Plus Jakarta Sans"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("""
        <div class='premium-card'>
            <h4>📝 Analytical Insight & Description</h4>
            <p><b>The rating distribution shows that:</b> The majority of products have ratings from 4 to 5 stars. This proves that Sephora's products have high quality and are favored by many customers. The rating of 4.5 stars has the highest number of products.</p>
        </div>
        """, unsafe_allow_html=True)

    # -------------------------------------------------------------
    # PLOT 10: INGREDIENTS WORD FREQUENCY CLOUD
    # -------------------------------------------------------------
    elif "Plot 10" in plot_num:
        st.markdown("<span class='badge'>PLOT 10</span>", unsafe_allow_html=True)
        st.subheader("Word Cloud of Ingredients")
        
        # Clean and aggregate ingredient tokens
        all_ingredients = " ".join(df['ingredients'].dropna().head(300).astype(str))
        
        # Pure pink-to-red custom colormap function for WordCloud
        def pink_red_color_func(word, font_size, position, orientation, random_state=None, **kwargs):
            return np.random.choice(SEPHORA_COLORS)

        # Plot WordCloud and display safely inside a matplotlib figure
        wc = WordCloud(
            background_color="white", 
            width=1000, 
            height=450,
            max_words=120,
            color_func=pink_red_color_func
        ).generate(all_ingredients)
        
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.imshow(wc, interpolation='bilinear')
        ax.axis("off")
        plt.tight_layout()
        st.pyplot(fig)

        st.markdown("""
        <div class='premium-card'>
            <h4>📝 Analytical Insight & Description</h4>
            <p><b>The word cloud of ingredients shows that:</b> The most common ingredients in Sephora's products are water, glycerin, phenoxyethanol, citric acid, sodium, and silica. These are common ingredients in skincare and cosmetic products, which are safe and effective for customers.</p>
        </div>
        """, unsafe_allow_html=True)

# --- 7. BRAND COMPARATOR / INTELLIGENCE PAGE ---
elif st.session_state.menu == "🧬 Brand Analytics":
    st.markdown("<h1 class='main-title'>Brand Strategic Analytics</h1>", unsafe_allow_html=True)
    st.markdown("<p class='sub-title'>Direct competitive intelligence comparative systems.</p>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        brand_a = st.selectbox("Select Brand A:", options=df['brand'].unique().tolist(), index=0)
    with col2:
        brand_b = st.selectbox("Select Brand B:", options=df['brand'].unique().tolist(), index=1)

    df_a = df[df['brand'] == brand_a]
    df_b = df[df['brand'] == brand_b]

    # Metrics layout
    col_a1, col_a2, col_b1, col_b2 = st.columns(4)
    with col_a1:
        st.markdown(f"""<div class='stat-box'><div class='stat-val'>${df_a['price'].mean():.2f}</div><div class='stat-lbl'>{brand_a} Avg Price</div></div>""", unsafe_allow_html=True)
    with col_a2:
        st.markdown(f"""<div class='stat-box'><div class='stat-val'>{df_a['love'].mean():.0f}</div><div class='stat-lbl'>{brand_a} Avg Love</div></div>""", unsafe_allow_html=True)
    with col_b1:
        st.markdown(f"""<div class='stat-box'><div class='stat-val'>${df_b['price'].mean():.2f}</div><div class='stat-lbl'>{brand_b} Avg Price</div></div>""", unsafe_allow_html=True)
    with col_b2:
        st.markdown(f"""<div class='stat-box'><div class='stat-val'>{df_b['love'].mean():.0f}</div><div class='stat-lbl'>{brand_b} Avg Love</div></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    
    # Combined analysis visualizer
    combo_df = pd.concat([df_a, df_b])
    fig = px.box(
        combo_df, 
        x='brand', 
        y='price', 
        color='brand',
        color_discrete_sequence=[SEPHORA_COLORS[3], SEPHORA_COLORS[6]],
        title="Price Segment Range Comparison",
        template="simple_white"
    )
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_family="Plus Jakarta Sans"
    )
    st.plotly_chart(fig, use_container_width=True)

# --- 8. RESEARCH TEAM PAGE ---
elif st.session_state.menu == "👥 Research Team":
    st.markdown("<h1 class='main-title'>Project Contributors</h1>", unsafe_allow_html=True)
    st.markdown("<p class='sub-title'>VGU Group 1 (D4) • Python Project Phase 2</p>", unsafe_allow_html=True)
    st.balloons()

    st.markdown("""
    <div class='premium-card'>
        <h3>🎓 Research and Development Group Profile</h3>
        <p>This analytics system was designed, programmed, and implemented by Group 1 (D4) as part of the formal Python Programming evaluation.</p>
        <table style='width: 100%; border-collapse: collapse; margin-top: 20px;'>
            <thead>
                <tr style='background-color: #FFF0F3; border-bottom: 2px solid #E91E63;'>
                    <th style='padding: 12px; text-align: left; color: #E91E63;'>Full Name</th>
                    <th style='padding: 12px; text-align: left; color: #E91E63;'>Student ID</th>
                    <th style='padding: 12px; text-align: left; color: #E91E63;'>Primary Assignment</th>
                </tr>
            </thead>
            <tbody>
                <tr style='border-bottom: 1px solid rgba(244, 143, 177, 0.15);'>
                    <td style='padding: 12px; font-weight: 600;'>Lê Thanh Đông Nghi</td>
                    <td style='padding: 12px;'>10625015</td>
                    <td style='padding: 12px;'>Group Leader, Project Deployment, Layout Coordination</td>
                </tr>
                <tr style='border-bottom: 1px solid rgba(244, 143, 177, 0.15);'>
                    <td style='padding: 12px; font-weight: 600;'>Phạm Hồng Minh</td>
                    <td style='padding: 12px;'>10625075</td>
                    <td style='padding: 12px;'>Business Logic Analyst, Plot 1-2 Development</td>
                </tr>
                <tr style='border-bottom: 1px solid rgba(244, 143, 177, 0.15);'>
                    <td style='padding: 12px; font-weight: 600;'>Nguyễn Mai Thanh</td>
                    <td style='padding: 12px;'>10325040</td>
                    <td style='padding: 12px;'>UX & Structure Strategy, Plot 3-4 Development</td>
                </tr>
                <tr style='border-bottom: 1px solid rgba(244, 143, 177, 0.15);'>
                    <td style='padding: 12px; font-weight: 600;'>Nguyễn Minh Yến Phương</td>
                    <td style='padding: 12px;'>10625041</td>
                    <td style='padding: 12px;'>Data Cleansing Engineer, Plot 9-10 Development</td>
                </tr>
                <tr style='border-bottom: 1px solid rgba(244, 143, 177, 0.15);'>
                    <td style='padding: 12px; font-weight: 600;'>Dương Thị Bình Minh</td>
                    <td style='padding: 12px;'>10625079</td>
                    <td style='padding: 12px;'>Visual Elements Designer, Plot 5-6 Development</td>
                </tr>
            </tbody>
        </table>
        <br>
        <p style='color: #880E4F; font-weight: 600; font-size: 0.95rem;'>Submitted successfully to lecturer Dr. Tan Do • Vietnamese-German University.</p>
    </div>
    """, unsafe_allow_html=True)