import streamlit as st
import pandas as pd
import mysql.connector

# -----------------------------
# Page Config
# -----------------------------
st.set_page_config(
    page_title="Cross-Market Analysis",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------
# Sidebar Menu (Radio Buttons with Emojis)
# -----------------------------
menu = st.sidebar.radio(
    "📌 Navigation Menu",
    [
        "🏠 Home",
        "📊 Filters & Data Exploration",
        "🛠️ SQL Query Runner",
        "💎 Top 3 Crypto Analysis"
    ]
)

# -----------------------------
# Database Connection
# -----------------------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="1709",
        database="cmadb"
    )

# -----------------------------
# Page 1: Filters & Data Exploration
# -----------------------------
if menu == "📊 Filters & Data Exploration":
    st.markdown("<h1 style='color:#2E8B57;'>📊 Filters & Data Exploration</h1>", unsafe_allow_html=True)
    st.caption("Crypto • Oil • Stock Market | SQL-powered analytics")

    # Date filters
    start_date = st.date_input("Start Date")
    end_date = st.date_input("End Date")

    conn = get_connection()

    def safe_avg(query, colname):
        result = pd.read_sql(query, conn)[colname][0]
        return round(result, 2) if result is not None else "No data"

    # Average queries
    btc_query = f"""SELECT AVG(price_usd) AS btc_avg FROM crypto_prices
                    WHERE coin_id='bitcoin' AND date BETWEEN '{start_date}' AND '{end_date}';"""
    oil_query = f"""SELECT AVG(price_usd) AS oil_avg FROM oil_prices
                    WHERE date BETWEEN '{start_date}' AND '{end_date}';"""
    sp500_query = f"""SELECT AVG(close) AS sp500_avg FROM stock_data
                      WHERE ticker='^GSPC' AND date BETWEEN '{start_date}' AND '{end_date}';"""
    nifty_query = f"""SELECT AVG(close) AS nifty_avg FROM stock_data
                      WHERE ticker='^NSEI' AND date BETWEEN '{start_date}' AND '{end_date}';"""

    btc_avg = safe_avg(btc_query, "btc_avg")
    oil_avg = safe_avg(oil_query, "oil_avg")
    sp500_avg = safe_avg(sp500_query, "sp500_avg")
    nifty_avg = safe_avg(nifty_query, "nifty_avg")

    # Horizontal metrics
    st.subheader("📈 Market Averages")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Bitcoin Avg ($)", btc_avg)
    col2.metric("Oil Avg ($)", oil_avg)
    col3.metric("S&P 500 Avg", sp500_avg)
    col4.metric("NIFTY Avg", nifty_avg)

    # Snapshot table
    snapshot_query = f"""
        SELECT d.date,
               c.price_usd AS bitcoin_price,
               o.price_usd AS oil_price,
               sp.close AS sp500,
               nf.close AS nifty
        FROM (SELECT DISTINCT date FROM crypto_prices
              WHERE date BETWEEN '{start_date}' AND '{end_date}') d
        LEFT JOIN crypto_prices c ON d.date = c.date AND c.coin_id='bitcoin'
        LEFT JOIN oil_prices o ON d.date = o.date
        LEFT JOIN stock_data sp ON d.date = sp.date AND sp.ticker='^GSPC'
        LEFT JOIN stock_data nf ON d.date = nf.date AND nf.ticker='^NSEI'
        ORDER BY d.date DESC;
    """
    df_snapshot = pd.read_sql(snapshot_query, conn)

    st.subheader("📅 Daily Market Snapshot")
    st.dataframe(df_snapshot, use_container_width=True)

# -----------------------------
# Page 2: SQL Query Runner
# -----------------------------
elif menu == "🛠️ SQL Query Runner":
    st.markdown("<h1 style='color:#1E90FF;'>🛠️ SQL Query Runner</h1>", unsafe_allow_html=True)
    st.caption("Run predefined SQL queries directly inside Streamlit")

    conn = get_connection()

    queries = {
        "Bitcoin Daily Prices": "SELECT date, price_usd FROM crypto_prices WHERE coin_id='bitcoin' ORDER BY date DESC;",
        "Oil Daily Prices": "SELECT date, price_usd FROM oil_prices ORDER BY date DESC;",
        "S&P 500 Daily Close": "SELECT date, close FROM stock_data WHERE ticker='^GSPC' ORDER BY date DESC;",
        "NIFTY Daily Close": "SELECT date, close FROM stock_data WHERE ticker='^NSEI' ORDER BY date DESC;",
        "Cross-Market Snapshot": """
            SELECT d.date,
                   c.price_usd AS bitcoin_price,
                   o.price_usd AS oil_price,
                   sp.close AS sp500,
                   nf.close AS nifty
            FROM (SELECT DISTINCT date FROM crypto_prices) d
            LEFT JOIN crypto_prices c ON d.date = c.date AND c.coin_id='bitcoin'
            LEFT JOIN oil_prices o ON d.date = o.date
            LEFT JOIN stock_data sp ON d.date = sp.date AND sp.ticker='^GSPC'
            LEFT JOIN stock_data nf ON d.date = nf.date AND nf.ticker='^NSEI'
            ORDER BY d.date DESC;
        """
    }

    selected_query_name = st.selectbox("Select a predefined SQL query", list(queries.keys()))

    if st.button("Run Query"):
        query = queries[selected_query_name]
        df = pd.read_sql(query, conn)
        st.subheader(f"Results: {selected_query_name}")
        st.dataframe(df, use_container_width=True)

# -----------------------------
# Page 3: Top 3 Crypto Analysis
# -----------------------------
elif menu == "💎 Top 3 Crypto Analysis":
    st.markdown("<h1 style='color:#FF69B4;'>💎 Top 3 Crypto Analysis</h1>", unsafe_allow_html=True)
    st.caption("Analyze daily price trends for top cryptocurrencies")

    # Top 3 coins
    top_coins = {"Bitcoin": "bitcoin", "Ethereum": "ethereum", "Cardano": "cardano"}
    selected_coin = st.selectbox("Select a cryptocurrency", list(top_coins.keys()))

    # Date filter
    start_date = st.date_input("Start Date")
    end_date = st.date_input("End Date")

    conn = get_connection()
    coin_id = top_coins[selected_coin]

    query = f"""
        SELECT date, price_usd
        FROM crypto_prices
        WHERE coin_id='{coin_id}'
          AND date BETWEEN '{start_date}' AND '{end_date}'
        ORDER BY date;
    """
    df_crypto = pd.read_sql(query, conn)

    # Line chart
    st.line_chart(df_crypto.set_index("date")["price_usd"])

    # Table
    st.subheader(f"Daily Prices: {selected_coin}")
    st.dataframe(df_crypto, use_container_width=True)

# -----------------------------
# Home Page
# -----------------------------
elif menu == "🏠 Home":
    st.markdown("<h1 style='color:#708090;'>🏠 Welcome to Cross-Market Analysis</h1>", unsafe_allow_html=True)
    st.caption("Navigate to Filters, SQL Query Runner, or Crypto Analysis for insights.")
