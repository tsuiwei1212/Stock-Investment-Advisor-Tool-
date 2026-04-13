"""
Streamlit Dashboard for Trading Bot Monitoring
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import asyncio
import sys
import os

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from trading_bot.data_manager import DataManager
from trading_bot.strategy_manager import StrategyManager
from trading_bot.risk_manager import RiskManager
from database.database import db_manager
from database.models import Trade, Position, PortfolioSnapshot, DailyPerformance

# Page configuration
st.set_page_config(
    page_title="Stock Trading Bot Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .positive {
        color: #00ff00;
    }
    .negative {
        color: #ff0000;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data(ttl=300)  # Cache for 5 minutes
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
    except Exception as e:
        st.error(f"Error fetching portfolio data: {e}")
        return pd.DataFrame()

@st.cache_data(ttl=300)
def get_trades_data():
    """Get trades data from database"""
    try:
        session = db_manager.get_session()
        trades = session.query(Trade).order_by(Trade.timestamp.desc()).limit(50).all()
        session.close()
        
        if trades:
            df = pd.DataFrame([{
                'timestamp': t.timestamp,
                'symbol': t.symbol,
                'action': t.action,
                'quantity': t.quantity,
                'price': t.price,
                'total_amount': t.total_amount,
                'strategy': t.strategy,
                'pnl': t.pnl
            } for t in trades])
            return df
        return pd.DataFrame()
    except Exception as e:
        st.error(f"Error fetching trades data: {e}")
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
    except Exception as e:
        st.error(f"Error fetching positions data: {e}")
        return pd.DataFrame()

def create_portfolio_chart(df):
    """Create portfolio value chart"""
    if df.empty:
        return go.Figure()
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df['timestamp'],
        y=df['total_value'],
        mode='lines',
        name='Portfolio Value',
        line=dict(color='#1f77b4', width=2)
    ))
    
    fig.update_layout(
        title='Portfolio Value Over Time',
        xaxis_title='Time',
        yaxis_title='Value ($)',
        hovermode='x unified',
        template='plotly_white'
    )
    
    return fig

def create_pnl_chart(df):
    """Create P&L chart"""
    if df.empty:
        return go.Figure()
    
    fig = go.Figure()
    
    colors = ['green' if pnl >= 0 else 'red' for pnl in df['daily_pnl']]
    
    fig.add_trace(go.Bar(
        x=df['timestamp'],
        y=df['daily_pnl'],
        name='Daily P&L',
        marker_color=colors
    ))
    
    fig.update_layout(
        title='Daily P&L',
        xaxis_title='Date',
        yaxis_title='P&L ($)',
        template='plotly_white'
    )
    
    return fig

def main():
    """Main dashboard function"""
    st.title("📈 Stock Trading Bot Dashboard")
    st.markdown("---")
    
    # Sidebar
    st.sidebar.title("Control Panel")
    
    # Refresh button
    if st.sidebar.button("🔄 Refresh Data"):
        st.cache_data.clear()
        st.rerun()
    
    # Bot status
    st.sidebar.subheader("Bot Status")
    bot_status = st.sidebar.selectbox(
        "Status",
        ["Running", "Stopped", "Error"],
        index=0
    )
    
    if bot_status == "Running":
        st.sidebar.success("🟢 Bot is Running")
    elif bot_status == "Stopped":
        st.sidebar.warning("🔴 Bot is Stopped")
    else:
        st.sidebar.error("🚨 Bot Error")
    
    # Market status
    st.sidebar.subheader("Market Status")
    market_open = st.sidebar.checkbox("Market Open", value=True)
    
    if market_open:
        st.sidebar.success("🟢 Market is Open")
    else:
        st.sidebar.warning("🔴 Market is Closed")
    
    # Main content
    # Portfolio Overview
    st.header("Portfolio Overview")
    
    # Get data
    portfolio_df = get_portfolio_data()
    trades_df = get_trades_data()
    positions_df = get_positions_data()
    
    # Key metrics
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
        portfolio_chart = create_portfolio_chart(portfolio_df)
        st.plotly_chart(portfolio_chart, use_container_width=True)
    
    with col2:
        st.subheader("Daily P&L")
        pnl_chart = create_pnl_chart(portfolio_df)
        st.plotly_chart(pnl_chart, use_container_width=True)
    
    # Current Positions
    st.header("Current Positions")
    
    if not positions_df.empty:
        # Format the dataframe for display
        display_df = positions_df.copy()
        display_df['entry_price'] = display_df['entry_price'].map('${:.2f}'.format)
        display_df['current_price'] = display_df['current_price'].map('${:.2f}'.format)
        display_df['unrealized_pnl'] = display_df['unrealized_pnl'].map('${:.2f}'.format)
        display_df['pnl_percentage'] = display_df['pnl_percentage'].map('{:.2f}%'.format)
        
        # Color code the P&L
        def color_pnl(val):
            color = 'green' if val >= 0 else 'red'
            return f'color: {color}'
        
        styled_df = display_df.style.applymap(color_pnl, subset=['unrealized_pnl', 'pnl_percentage'])
        st.dataframe(styled_df, use_container_width=True)
    else:
        st.info("No open positions")
    
    # Recent Trades
    st.header("Recent Trades")
    
    if not trades_df.empty:
        # Format the dataframe for display
        display_trades = trades_df.copy()
        display_trades['price'] = display_trades['price'].map('${:.2f}'.format)
        display_trades['total_amount'] = display_trades['total_amount'].map('${:.2f}'.format)
        
        if 'pnl' in display_trades.columns:
            display_trades['pnl'] = display_trades['pnl'].fillna(0).map('${:.2f}'.format)
        
        st.dataframe(display_trades, use_container_width=True)
    else:
        st.info("No recent trades")
    
    # Strategy Performance
    st.header("Strategy Performance")
    
    if not trades_df.empty:
        strategy_performance = trades_df.groupby('strategy').agg({
            'symbol': 'count',
            'pnl': 'sum'
        }).rename(columns={'symbol': 'trade_count'})
        
        if 'pnl' in strategy_performance.columns:
            strategy_performance['win_rate'] = (
                trades_df[trades_df['pnl'] > 0].groupby('strategy').size() / 
                trades_df.groupby('strategy').size()
            ).fillna(0)
        
        st.dataframe(strategy_performance, use_container_width=True)
    else:
        st.info("No strategy data available")
    
    # Footer
    st.markdown("---")
    st.markdown(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()
