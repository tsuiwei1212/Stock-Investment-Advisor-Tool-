"""
Enhanced Streamlit Dashboard with Stock Search and Valuation Visualization
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import asyncio
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from trading_bot.data_manager import DataManager
from trading_bot.stock_valuation import StockValuation
from trading_bot.fear_greed_index import FearGreedIndex
from trading_bot.risk_manager import RiskManager
from database.database import db_manager
from database.models import Trade, Position, PortfolioSnapshot

st.set_page_config(
    page_title="Stock Trading Bot Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
    }
    .positive { color: #00ff00; }
    .negative { color: #ff0000; }
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        padding-left: 20px;
        padding-right: 20px;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data(ttl=300)
def get_portfolio_data():
    """Get portfolio data from database"""
    try:
        session = db_manager.get_session()
        snapshots = session.query(PortfolioSnapshot).order_by(PortfolioSnapshot.timestamp.desc()).limit(100).all()
        session.close()
        
        if snapshots:
            df = pd.DataFrame([{
                'timestamp': s.timestamp,
                'total_value': s.total_value,
                'available_cash': s.available_cash,
                'daily_pnl': s.daily_pnl,
                'position_count': s.position_count,
                'leverage': s.leverage
            } for s in snapshots])
            return df
        return pd.DataFrame()
    except:
        return pd.DataFrame()

@st.cache_data(ttl=60)
def get_positions_data():
    """Get current positions data"""
    try:
        session = db_manager.get_session()
        positions = session.query(Position).filter(Position.is_active == True).all()
        session.close()
        
        if positions:
            df = pd.DataFrame([{
                'symbol': p.symbol,
                'quantity': p.quantity,
                'entry_price': p.entry_price,
                'current_price': p.current_price,
                'unrealized_pnl': p.unrealized_pnl,
                'pnl_percentage': (p.current_price - p.entry_price) / p.entry_price * 100,
                'entry_date': p.entry_date
            } for p in positions])
            return df
        return pd.DataFrame()
    except:
        return pd.DataFrame()

def create_valuation_chart(symbol: str, lookback_days: int = 365):
    """Create stock price chart with valuation zones"""
    try:
        from trading_bot.simple_stock_fetcher import simple_fetcher
        
        valuation = StockValuation()
        zones = valuation.get_valuation_zones(symbol, lookback_days)
        
        if not zones:
            return go.Figure()
        
        # Get historical data using simple_fetcher
        hist_data = simple_fetcher.get_historical_data(symbol, period="1y")
        
        if hist_data.empty:
            return go.Figure()
        
        fig = go.Figure()
        
        # Add valuation zones as filled areas
        # Cheap zone (green)
        fig.add_trace(go.Scatter(
            x=hist_data.index,
            y=[zones['cheap_max']] * len(hist_data),
            fill=None,
            mode='lines',
            line=dict(width=0),
            showlegend=False,
            hoverinfo='skip'
        ))
        
        fig.add_trace(go.Scatter(
            x=hist_data.index,
            y=[zones['min_price']] * len(hist_data),
            fill='tonexty',
            mode='lines',
            line=dict(width=0),
            fillcolor='rgba(0, 255, 0, 0.1)',
            name='Cheap Zone',
            hoverinfo='skip'
        ))
        
        # Fair zone (yellow)
        fig.add_trace(go.Scatter(
            x=hist_data.index,
            y=[zones['fair_max']] * len(hist_data),
            fill=None,
            mode='lines',
            line=dict(width=0),
            showlegend=False,
            hoverinfo='skip'
        ))
        
        fig.add_trace(go.Scatter(
            x=hist_data.index,
            y=[zones['fair_min']] * len(hist_data),
            fill='tonexty',
            mode='lines',
            line=dict(width=0),
            fillcolor='rgba(255, 255, 0, 0.1)',
            name='Fair Value Zone',
            hoverinfo='skip'
        ))
        
        # Expensive zone (red)
        fig.add_trace(go.Scatter(
            x=hist_data.index,
            y=[zones['max_price']] * len(hist_data),
            fill=None,
            mode='lines',
            line=dict(width=0),
            showlegend=False,
            hoverinfo='skip'
        ))
        
        fig.add_trace(go.Scatter(
            x=hist_data.index,
            y=[zones['expensive_min']] * len(hist_data),
            fill='tonexty',
            mode='lines',
            line=dict(width=0),
            fillcolor='rgba(255, 0, 0, 0.1)',
            name='Expensive Zone',
            hoverinfo='skip'
        ))
        
        # Add actual price line
        fig.add_trace(go.Scatter(
            x=hist_data.index,
            y=hist_data['Close'],
            mode='lines',
            name='Stock Price',
            line=dict(color='#1f77b4', width=2),
            hovertemplate='<b>Date:</b> %{x}<br><b>Price:</b> $%{y:.2f}<extra></extra>'
        ))
        
        # Add current price marker
        fig.add_trace(go.Scatter(
            x=[hist_data.index[-1]],
            y=[zones['current_price']],
            mode='markers',
            name='Current Price',
            marker=dict(size=10, color='red'),
            hovertemplate='<b>Current:</b> $%{y:.2f}<extra></extra>'
        ))
        
        fig.update_layout(
            title=f'{symbol} Price with Valuation Zones',
            xaxis_title='Date',
            yaxis_title='Price ($)',
            hovermode='x unified',
            template='plotly_white',
            height=500
        )
        
        return fig
        
    except Exception as e:
        st.error(f"Error creating valuation chart: {e}")
        return go.Figure()

def stock_search_tab():
    """Stock search and analysis tab"""
    st.header("🔍 Stock Search & Analysis")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        symbol = st.text_input("Enter Stock Symbol", value="AAPL", max_chars=10).upper()
    
    with col2:
        lookback = st.selectbox("Lookback Period", [30, 90, 180, 365], index=3)
    
    if st.button("🔍 Search", type="primary"):
        if symbol:
            with st.spinner(f"Analyzing {symbol}..."):
                # Get stock info
                valuation = StockValuation()
                stock_info = valuation.get_stock_info(symbol)
                
                if 'error' in stock_info:
                    st.error(f"Error fetching data for {symbol}: {stock_info['error']}")
                    return
                
                # Display basic info
                st.subheader(f"{stock_info['name']} ({symbol})")
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Current Price", f"${stock_info['current_price']:.2f}")
                
                with col2:
                    market_cap_b = stock_info['market_cap'] / 1e9 if stock_info['market_cap'] else 0
                    st.metric("Market Cap", f"${market_cap_b:.2f}B")
                
                with col3:
                    pe = stock_info['pe_ratio'] if stock_info['pe_ratio'] else 0
                    st.metric("P/E Ratio", f"{pe:.2f}" if pe else "N/A")
                
                with col4:
                    pb = stock_info['pb_ratio'] if stock_info['pb_ratio'] else 0
                    st.metric("P/B Ratio", f"{pb:.2f}" if pb else "N/A")
                
                # Additional info
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Sector", stock_info['sector'])
                
                with col2:
                    st.metric("Industry", stock_info['industry'])
                
                with col3:
                    div_yield = stock_info['dividend_yield'] * 100 if stock_info['dividend_yield'] else 0
                    st.metric("Dividend Yield", f"{div_yield:.2f}%" if div_yield else "N/A")
                
                with col4:
                    beta = stock_info['beta'] if stock_info['beta'] else 0
                    st.metric("Beta", f"{beta:.2f}" if beta else "N/A")
                
                # Valuation Analysis
                st.subheader("📊 Valuation Analysis")
                
                metrics = valuation.calculate_valuation(symbol, lookback)
                
                if metrics:
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        # Color code based on classification
                        if metrics.is_cheap:
                            st.success(f"**Classification:** {metrics.classification}")
                        elif metrics.is_expensive:
                            st.error(f"**Classification:** {metrics.classification}")
                        else:
                            st.info(f"**Classification:** {metrics.classification}")
                    
                    with col2:
                        st.metric("Valuation Score", f"{metrics.valuation_score:.1f}/100")
                    
                    with col3:
                        st.metric("Price Percentile", f"{metrics.price_percentile:.1f}%")
                    
                    # More metrics
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("200-day SMA", f"${metrics.sma_200:.2f}")
                    
                    with col2:
                        distance_pct = metrics.distance_from_sma * 100
                        st.metric("Distance from SMA", f"{distance_pct:+.2f}%")
                    
                    with col3:
                        st.metric("365-day Avg", f"${metrics.avg_price_365d:.2f}")
                    
                    # Recommendation
                    st.subheader("💡 Recommendation")
                    if metrics.is_cheap:
                        st.success("✅ **BUY SIGNAL** - Stock appears undervalued based on multiple metrics")
                    elif metrics.is_expensive:
                        st.error("⚠️ **SELL SIGNAL** - Stock appears overvalued, consider taking profits")
                    else:
                        st.info("➡️ **HOLD** - Stock is fairly valued, wait for better entry/exit points")
                
                # Price Chart with Valuation Zones
                st.subheader("📈 Price History with Valuation Zones")
                chart = create_valuation_chart(symbol, lookback)
                st.plotly_chart(chart, use_container_width=True)
                
                # Description
                if stock_info.get('description') and stock_info['description'] != 'N/A':
                    with st.expander("📄 Company Description"):
                        st.write(stock_info['description'])

def portfolio_tab():
    """Portfolio overview tab"""
    st.header("📊 Portfolio Overview")
    
    portfolio_df = get_portfolio_data()
    positions_df = get_positions_data()
    
    if not portfolio_df.empty:
        latest = portfolio_df.iloc[0]
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Portfolio Value",
                f"${latest['total_value']:,.2f}",
                delta=f"${latest['daily_pnl']:,.2f}"
            )
        
        with col2:
            st.metric(
                "Available Cash",
                f"${latest['available_cash']:,.2f}"
            )
        
        with col3:
            st.metric(
                "Open Positions",
                latest['position_count']
            )
        
        with col4:
            st.metric(
                "Leverage",
                f"{latest['leverage']:.2%}"
            )
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Portfolio Performance")
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=portfolio_df['timestamp'],
                y=portfolio_df['total_value'],
                mode='lines',
                name='Portfolio Value',
                line=dict(color='#1f77b4', width=2)
            ))
            fig.update_layout(
                xaxis_title='Time',
                yaxis_title='Value ($)',
                hovermode='x unified',
                template='plotly_white'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Daily P&L")
            colors = ['green' if pnl >= 0 else 'red' for pnl in portfolio_df['daily_pnl']]
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=portfolio_df['timestamp'],
                y=portfolio_df['daily_pnl'],
                marker_color=colors
            ))
            fig.update_layout(
                xaxis_title='Date',
                yaxis_title='P&L ($)',
                template='plotly_white'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Current Positions
    st.subheader("Current Positions")
    
    if not positions_df.empty:
        display_df = positions_df.copy()
        display_df['entry_price'] = display_df['entry_price'].map('${:.2f}'.format)
        display_df['current_price'] = display_df['current_price'].map('${:.2f}'.format)
        display_df['unrealized_pnl'] = display_df['unrealized_pnl'].map('${:.2f}'.format)
        display_df['pnl_percentage'] = display_df['pnl_percentage'].map('{:.2f}%'.format)
        
        st.dataframe(display_df, use_container_width=True)
    else:
        st.info("No open positions")

def market_sentiment_tab():
    """Market sentiment tab with Fear & Greed Index"""
    st.header("😱 Market Sentiment")
    
    fear_greed = FearGreedIndex()
    summary = fear_greed.get_market_sentiment_summary()
    
    if summary.get('available'):
        value = summary['current_value']
        classification = summary['classification']
        
        # Large display of current value
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            # Color based on value
            if value <= 25:
                color = "#00ff00"
                emoji = "😱"
            elif value <= 45:
                color = "#90EE90"
                emoji = "😰"
            elif value <= 55:
                color = "#FFD700"
                emoji = "😐"
            elif value <= 75:
                color = "#FFA500"
                emoji = "😊"
            else:
                color = "#ff0000"
                emoji = "🤑"
            
            st.markdown(f"""
            <div style='text-align: center; padding: 2rem; background-color: {color}20; border-radius: 1rem;'>
                <h1 style='font-size: 5rem; margin: 0;'>{emoji}</h1>
                <h2 style='font-size: 3rem; margin: 0;'>{value}</h2>
                <h3 style='margin: 0.5rem 0;'>{classification}</h3>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Current Value", value)
        
        with col2:
            prev_close = summary.get('previous_close', 0)
            delta = value - prev_close if prev_close else 0
            st.metric("Previous Close", prev_close, delta=delta)
        
        with col3:
            st.metric("Previous Week", summary.get('previous_week', 'N/A'))
        
        with col4:
            st.metric("Previous Month", summary.get('previous_month', 'N/A'))
        
        # Trend
        st.subheader("📈 Trend")
        st.info(summary['trend'])
        
        # Recommendation
        st.subheader("💡 Investment Recommendation")
        if value <= 30:
            st.success(summary['recommendation'])
        elif value >= 70:
            st.error(summary['recommendation'])
        else:
            st.info(summary['recommendation'])
        
        # Gauge chart
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=value,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Fear & Greed Index"},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': color},
                'steps': [
                    {'range': [0, 25], 'color': "#90EE90"},
                    {'range': [25, 45], 'color': "#FFFF99"},
                    {'range': [45, 55], 'color': "#FFD700"},
                    {'range': [55, 75], 'color': "#FFA500"},
                    {'range': [75, 100], 'color': "#FF6B6B"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': value
                }
            }
        ))
        
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.error("Fear & Greed Index data unavailable")

def main():
    """Main dashboard function"""
    st.title("📈 Stock Trading Bot Dashboard")
    
    # Sidebar
    st.sidebar.title("Control Panel")
    
    if st.sidebar.button("🔄 Refresh Data"):
        st.cache_data.clear()
        st.rerun()
    
    st.sidebar.markdown("---")
    st.sidebar.subheader("Bot Status")
    st.sidebar.success("🟢 Bot is Running")
    
    st.sidebar.markdown("---")
    st.sidebar.subheader("Quick Links")
    st.sidebar.markdown("[📄 Strategy Guide](TRADING_STRATEGY.txt)")
    st.sidebar.markdown("[⚙️ Configuration](.env)")
    
    # Main tabs
    tab1, tab2, tab3 = st.tabs(["📊 Portfolio", "🔍 Stock Search", "😱 Market Sentiment"])
    
    with tab1:
        portfolio_tab()
    
    with tab2:
        stock_search_tab()
    
    with tab3:
        market_sentiment_tab()
    
    # Footer
    st.markdown("---")
    st.markdown(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()
