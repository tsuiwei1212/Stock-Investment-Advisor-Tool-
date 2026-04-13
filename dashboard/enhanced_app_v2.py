"""
Enhanced Dashboard V2 with Dynamic Valuation and Strategy Suggestions
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from trading_bot.simple_stock_fetcher import simple_fetcher
from trading_bot.dynamic_valuation import dynamic_valuation
from trading_bot.strategy_advisor import strategy_advisor
from trading_bot.ai_strategy_advisor import ai_advisor
from trading_bot.portfolio_chatbot import portfolio_chatbot
from trading_bot.fear_greed_index import FearGreedIndex
from trading_bot.robinhood_broker import RobinhoodBroker
from database.database import db_manager
from database.models import PortfolioSnapshot

st.set_page_config(
    page_title="Portfolio Advisor Dashboard",
    page_icon="📊",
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
    .suggestion-box {
        background-color: #e8f4f8;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 0.5rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ffc107;
        margin: 0.5rem 0;
    }
    .opportunity-box {
        background-color: #d4edda;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #28a745;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

def create_dynamic_valuation_chart(symbol: str):
    """Create chart with dynamic daily valuation zones"""
    try:
        # Get historical data
        hist_data = simple_fetcher.get_historical_data(symbol, period="1y")
        
        if hist_data.empty:
            st.error(f"No data available for {symbol}")
            return None
        
        # Calculate dynamic zones
        zones_df = dynamic_valuation.calculate_daily_zones(hist_data)
        
        if zones_df.empty:
            st.error("Unable to calculate valuation zones")
            return None
        
        # Get color scheme
        colors = dynamic_valuation.get_zone_colors()
        
        fig = go.Figure()
        
        # Add dynamic zones as filled areas
        # Very Cheap Zone (Bright Green)
        fig.add_trace(go.Scatter(
            x=zones_df.index,
            y=zones_df['cheap_zone'].values.tolist(),
            fill=None,
            mode='lines',
            line=dict(width=0),
            showlegend=False,
            hoverinfo='skip'
        ))
        
        # Create floor array
        floor_value = float(zones_df['Close'].min()) * 0.95
        floor_array = [floor_value] * len(zones_df)
        
        fig.add_trace(go.Scatter(
            x=zones_df.index,
            y=floor_array,
            fill='tonexty',
            mode='lines',
            line=dict(width=0),
            fillcolor=colors['very_cheap'],
            name='Very Cheap Zone',
            hoverinfo='skip'
        ))
        
        # Cheap Zone (Light Green)
        fig.add_trace(go.Scatter(
            x=zones_df.index,
            y=zones_df['fair_zone_low'].values.tolist(),
            fill='tonexty',
            mode='lines',
            line=dict(width=0),
            fillcolor=colors['cheap'],
            name='Cheap Zone',
            hoverinfo='skip'
        ))
        
        # Fair Value Zone (Yellow)
        fig.add_trace(go.Scatter(
            x=zones_df.index,
            y=zones_df['fair_zone_high'].values.tolist(),
            fill='tonexty',
            mode='lines',
            line=dict(width=0),
            fillcolor=colors['fair'],
            name='Fair Value Zone',
            hoverinfo='skip'
        ))
        
        # Expensive Zone (Orange)
        fig.add_trace(go.Scatter(
            x=zones_df.index,
            y=zones_df['expensive_zone'].values.tolist(),
            fill='tonexty',
            mode='lines',
            line=dict(width=0),
            fillcolor=colors['expensive'],
            name='Expensive Zone',
            hoverinfo='skip'
        ))
        
        # Very Expensive Zone (Red)
        ceiling_value = float(zones_df['Close'].max()) * 1.05
        ceiling_array = [ceiling_value] * len(zones_df)
        
        fig.add_trace(go.Scatter(
            x=zones_df.index,
            y=ceiling_array,
            fill='tonexty',
            mode='lines',
            line=dict(width=0),
            fillcolor=colors['very_expensive'],
            name='Very Expensive Zone',
            hoverinfo='skip'
        ))
        
        # Add actual price line (Blue - distinct from zones)
        fig.add_trace(go.Scatter(
            x=zones_df.index,
            y=zones_df['Close'].values.tolist(),
            mode='lines',
            name='Stock Price',
            line=dict(color=colors['price_line'], width=3),
            hovertemplate='<b>Date:</b> %{x}<br><b>Price:</b> $%{y:.2f}<br><b>Zone:</b> %{text}<extra></extra>',
            text=zones_df['zone_classification'].values.tolist()
        ))
        
        # Add current price marker
        current_price = float(zones_df['Close'].iloc[-1])
        current_date = zones_df.index[-1]
        
        fig.add_trace(go.Scatter(
            x=[current_date],
            y=[current_price],
            mode='markers',
            name='Current Price',
            marker=dict(size=15, color='red', symbol='diamond'),
            hovertemplate=f'<b>Current Price:</b> ${current_price:.2f}<extra></extra>'
        ))
        
        fig.update_layout(
            title=f'{symbol} - Dynamic Valuation Zones (Daily Calculated)',
            xaxis_title='Date',
            yaxis_title='Price ($)',
            hovermode='x unified',
            height=600,
            showlegend=True,
            legend=dict(
                yanchor="top",
                y=0.99,
                xanchor="left",
                x=0.01
            )
        )
        
        return fig, zones_df
        
    except Exception as e:
        st.error(f"Error creating valuation chart: {e}")
        return None, None

# Main Dashboard
st.title("📊 Portfolio Advisor Dashboard")
st.markdown("**AI-Powered Portfolio Analysis & Strategy Suggestions**")

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    
    # Refresh button
    if st.button("🔄 Refresh Data"):
        st.cache_data.clear()
        st.rerun()
    
    st.markdown("---")
    st.markdown("### Navigation")
    st.markdown("- 📈 Portfolio Review")
    st.markdown("- 🔍 Stock Analysis")
    st.markdown("- 💡 Strategy Advisor (includes Market Sentiment)")

# Create tabs
tab1, tab2, tab3 = st.tabs(["📈 Portfolio Review", "🔍 Stock Analysis", "💡 Strategy Advisor"])

# Tab 1: Portfolio Review (Robinhood Integration)
with tab1:
    st.header("Portfolio Overview - Robinhood Account")
    
    # Initialize Robinhood broker
    try:
        from config.settings import settings
        broker = RobinhoodBroker()
        
        # Login to Robinhood
        with st.spinner("Connecting to Robinhood..."):
            if broker.login():
                st.success("✅ Connected to Robinhood")
                
                # Get portfolio data
                account_info = broker.get_account_info()
                positions = broker.get_positions()
                
                if account_info:
                    # Display metrics
                    col1, col2, col3, col4 = st.columns(4)
                    
                    total_value = float(account_info.get('equity', 0))
                    cash = float(account_info.get('cash', 0))
                    buying_power = float(account_info.get('buying_power', 0))
                    
                    with col1:
                        st.metric("Total Equity", f"${total_value:,.2f}")
                    with col2:
                        st.metric("Available Cash", f"${cash:,.2f}")
                    with col3:
                        st.metric("Buying Power", f"${buying_power:,.2f}")
                    with col4:
                        st.metric("Positions", len(positions))
                    
                    st.markdown("---")
                    
                    # Display positions
                    if positions:
                        st.subheader("Current Positions")
                        
                        positions_list = []
                        for pos in positions:
                            symbol = pos.get('symbol', 'N/A')
                            quantity = float(pos.get('quantity', 0))
                            avg_buy_price = float(pos.get('average_buy_price', 0))
                            current_price = float(pos.get('current_price', 0))
                            
                            if quantity > 0:
                                value = quantity * current_price
                                pnl_pct = ((current_price - avg_buy_price) / avg_buy_price * 100) if avg_buy_price > 0 else 0
                                pnl_amount = (current_price - avg_buy_price) * quantity
                                
                                positions_list.append({
                                    'Symbol': symbol,
                                    'Shares': quantity,
                                    'Entry Price': f"${avg_buy_price:.2f}",
                                    'Current Price': f"${current_price:.2f}",
                                    'P&L %': f"{pnl_pct:+.2f}%",
                                    'P&L $': f"${pnl_amount:+,.2f}",
                                    'Value': f"${value:,.2f}",
                                    'Value_numeric': value
                                })
                        
                        if positions_list:
                            positions_df = pd.DataFrame(positions_list)
                            
                            # Display table
                            display_df = positions_df.drop('Value_numeric', axis=1)
                            st.dataframe(display_df, use_container_width=True)
                            
                            # Portfolio allocation chart
                            fig_allocation = px.pie(
                                positions_df,
                                values='Value_numeric',
                                names='Symbol',
                                title='Portfolio Allocation',
                                hole=0.3
                            )
                            fig_allocation.update_traces(textposition='inside', textinfo='percent+label')
                            st.plotly_chart(fig_allocation, use_container_width=True)
                            
                            # Summary statistics
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                total_invested = sum([float(p['Shares']) * float(p['Entry Price'].replace('$','')) for p in positions_list])
                                st.metric("Total Invested", f"${total_invested:,.2f}")
                            
                            with col2:
                                total_value_positions = sum([p['Value_numeric'] for p in positions_list])
                                st.metric("Positions Value", f"${total_value_positions:,.2f}")
                            
                            with col3:
                                total_pnl = total_value_positions - total_invested
                                total_pnl_pct = (total_pnl / total_invested * 100) if total_invested > 0 else 0
                                st.metric("Total P&L", f"${total_pnl:+,.2f}", f"{total_pnl_pct:+.2f}%")
                        else:
                            st.info("No positions found in your portfolio")
                    else:
                        st.info("No positions found in your portfolio")
                else:
                    st.error("Unable to fetch portfolio data")
            else:
                st.error("❌ Failed to connect to Robinhood. Please check your credentials in .env file")
                st.info("Make sure ROBINHOOD_USERNAME and ROBINHOOD_PASSWORD are set correctly")
    
    except Exception as e:
        st.error(f"Error connecting to Robinhood: {e}")
        st.info("Please ensure your Robinhood credentials are configured in the .env file")
        
        # Show configuration help
        with st.expander("📝 Configuration Help"):
            st.markdown("""
            **To connect your Robinhood account:**
            
            1. Open the `.env` file in the project root
            2. Set your credentials:
               ```
               ROBINHOOD_USERNAME=your_email@example.com
               ROBINHOOD_PASSWORD=your_password
               ```
            3. Save the file and refresh this dashboard
            
            **Note:** Your credentials are stored locally and never shared.
            """)

# Tab 2: Stock Analysis with Dynamic Valuation
with tab2:
    st.header("Stock Analysis with Dynamic Valuation")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        symbol_input = st.text_input("Enter Stock Symbol", value="AAPL", key="stock_symbol")
    
    with col2:
        search_button = st.button("🔍 Analyze", type="primary")
    
    if search_button or symbol_input:
        symbol = symbol_input.upper().strip()
        
        with st.spinner(f"Analyzing {symbol}..."):
            # Get stock info
            stock_info = simple_fetcher.get_stock_info(symbol)
            
            if 'error' in stock_info:
                st.error(f"Error: {stock_info['error']}")
            else:
                # Display stock info
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Current Price", f"${stock_info.get('current_price', 0):.2f}")
                with col2:
                    st.metric("Market Cap", f"${stock_info.get('market_cap', 0)/1e9:.2f}B")
                with col3:
                    pe = stock_info.get('pe_ratio')
                    st.metric("P/E Ratio", f"{pe:.2f}" if pe else "N/A")
                with col4:
                    pb = stock_info.get('pb_ratio')
                    st.metric("P/B Ratio", f"{pb:.2f}" if pb else "N/A")
                
                st.markdown("---")
                
                # Create dynamic valuation chart
                chart_result = create_dynamic_valuation_chart(symbol)
                
                if chart_result and chart_result[0]:
                    fig, zones_df = chart_result
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Current valuation analysis
                    st.subheader("Current Valuation Analysis")
                    
                    hist_data = simple_fetcher.get_historical_data(symbol, period="1y")
                    current_val = dynamic_valuation.get_current_valuation(hist_data)
                    
                    if current_val:
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            classification = current_val['classification']
                            color_map = {
                                'Very Cheap': '🟢',
                                'Cheap': '🟢',
                                'Fair Value': '🟡',
                                'Expensive': '🟠',
                                'Very Expensive': '🔴'
                            }
                            st.markdown(f"### {color_map.get(classification, '⚪')} {classification}")
                        
                        with col2:
                            score = dynamic_valuation.calculate_valuation_score(hist_data)
                            st.metric("Valuation Score", f"{score:.1f}/100", 
                                     help="0 = Very Cheap, 100 = Very Expensive")
                        
                        with col3:
                            rsi = current_val.get('RSI', 50)
                            rsi_signal = "Oversold" if rsi < 30 else "Overbought" if rsi > 70 else "Neutral"
                            st.metric("RSI (14-day)", f"{rsi:.1f}", rsi_signal)
                        
                        # Zone boundaries
                        st.markdown("### Current Zone Boundaries")
                        zone_data = pd.DataFrame({
                            'Zone': ['Very Cheap', 'Cheap', 'Fair Value', 'Expensive', 'Very Expensive'],
                            'Price Range': [
                                f"< ${current_val['cheap_zone']:.2f}",
                                f"${current_val['cheap_zone']:.2f} - ${current_val['fair_zone_low']:.2f}",
                                f"${current_val['fair_zone_low']:.2f} - ${current_val['fair_zone_high']:.2f}",
                                f"${current_val['fair_zone_high']:.2f} - ${current_val['expensive_zone']:.2f}",
                                f"> ${current_val['expensive_zone']:.2f}"
                            ]
                        })
                        st.dataframe(zone_data, use_container_width=True)
                        
                        # Investment recommendation
                        st.markdown("### Investment Recommendation")
                        if classification in ['Very Cheap', 'Cheap']:
                            st.markdown('<div class="opportunity-box">✅ <b>BUY SIGNAL:</b> Stock is trading in cheap zone. Good long-term entry point.</div>', unsafe_allow_html=True)
                        elif classification == 'Fair Value':
                            st.markdown('<div class="suggestion-box">➡️ <b>HOLD:</b> Stock is fairly valued. Monitor for better entry/exit points.</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="warning-box">⚠️ <b>CAUTION:</b> Stock is trading in expensive zone. Consider waiting for pullback.</div>', unsafe_allow_html=True)

# Tab 3: Strategy Advisor
with tab3:
    st.header("💡 AI-Powered Strategy Suggestions")
    
    # Get Fear & Greed Index
    try:
        fg_index = FearGreedIndex()
        fg_data = fg_index.get_current_index()
        fear_greed_value = fg_data.get('value', 50)
    except:
        fear_greed_value = 50
    
    # Get real portfolio data from Robinhood
    try:
        broker = RobinhoodBroker()
        
        if broker.login():
            rh_account = broker.get_account_info()
            rh_positions = broker.get_positions()
            
            # Prepare portfolio data for analysis
            portfolio_data = {
                'total_value': float(rh_account.get('equity', 0)),
                'available_cash': float(rh_account.get('cash', 0)),
                'daily_pnl': 0  # Daily P&L not available from get_account_info
            }
            
            # Prepare positions data for analysis
            positions = []
            for pos in rh_positions:
                quantity = float(pos.get('quantity', 0))
                if quantity > 0:
                    symbol = pos.get('symbol', 'N/A')
                    avg_buy_price = float(pos.get('average_buy_price', 0))
                    current_price = float(pos.get('current_price', 0))
                    value = quantity * current_price
                    pnl_pct = ((current_price - avg_buy_price) / avg_buy_price * 100) if avg_buy_price > 0 else 0
                    
                    # Get stock info for sector
                    stock_info = simple_fetcher.get_stock_info(symbol)
                    sector = stock_info.get('sector', 'Unknown')
                    
                    # Calculate holding days (approximate - would need purchase date from Robinhood)
                    holding_days = 30  # Default estimate
                    
                    positions.append({
                        'symbol': symbol,
                        'value': value,
                        'pnl_percentage': pnl_pct,
                        'holding_days': holding_days,
                        'sector': sector
                    })
        else:
            # Fallback to empty portfolio if login fails
            st.warning("Unable to connect to Robinhood. Using empty portfolio for analysis.")
            portfolio_data = {
                'total_value': 0,
                'available_cash': 0,
                'daily_pnl': 0
            }
            positions = []
    
    except Exception as e:
        st.warning(f"Unable to fetch Robinhood data: {e}. Using empty portfolio for analysis.")
        portfolio_data = {
            'total_value': 0,
            'available_cash': 0,
            'daily_pnl': 0
        }
        positions = []
    
    # Get AI-powered comprehensive analysis
    # Note: recent_transactions would come from Robinhood order history
    # For now, we'll pass None and implement later
    analysis = ai_advisor.analyze_portfolio_comprehensive(
        portfolio_data, 
        positions,
        recent_transactions=None  # TODO: Fetch from Robinhood
    )
    
    # Display Portfolio Score
    score = analysis['portfolio_score']
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.markdown(f"### 📊 Portfolio Health Score: {score}/100")
        if score >= 70:
            st.success("✅ Excellent - Portfolio is well-managed")
        elif score >= 50:
            st.info("➡️ Good - Minor improvements recommended")
        elif score >= 30:
            st.warning("⚠️ Fair - Several issues need attention")
        else:
            st.error("❌ Poor - Immediate action required")
    
    with col2:
        st.metric("Fear & Greed", analysis['fear_greed_value'], analysis['fear_greed_classification'])
    
    with col3:
        risk_level = analysis['risk_assessment']['risk_level'].split()[0]
        st.metric("Risk Level", risk_level)
    
    st.markdown("---")
    
    # Market Insights Section
    st.markdown("## 🌍 Market Insights & Current Trends")
    
    market_insights = analysis['market_insights']
    
    # Current Sentiment
    st.markdown("### Current Market Sentiment")
    st.markdown(market_insights['current_sentiment'])
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📈 Market Trends")
        for trend in market_insights['market_trends']:
            st.markdown(f"- {trend}")
    
    with col2:
        st.markdown("### 🎯 Sector Rotation Insights")
        sector_insights = market_insights['sector_rotation']
        st.markdown(f"**Defensive:** {sector_insights['defensive']}")
        st.markdown(f"**Aggressive:** {sector_insights['aggressive']}")
        st.markdown(f"**Avoid:** {sector_insights['avoid']}")
    
    st.markdown("---")
    
    # Key Concerns and Opportunities
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### ⚠️ Key Market Concerns")
        for concern in market_insights['key_concerns']:
            st.markdown(f'<div class="warning-box">{concern}</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown("### ✅ Current Opportunities")
        for opp in market_insights['opportunities']:
            st.markdown(f'<div class="opportunity-box">{opp}</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Recent Trade Analysis (if available)
    if analysis['trade_analysis']:
        st.markdown("## 📊 Recent Trade Performance Analysis")
        
        trade_analysis = analysis['trade_analysis']
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Trades Analyzed", len(trade_analysis['good_trades']) + len(trade_analysis['bad_trades']))
        with col2:
            st.metric("Good Trades", len(trade_analysis['good_trades']))
        with col3:
            win_rate = trade_analysis.get('win_rate', 0)
            st.metric("Win Rate", f"{win_rate:.0f}%")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if trade_analysis['good_trades']:
                st.markdown("### ✅ Good Trades")
                for trade in trade_analysis['good_trades']:
                    st.markdown(f"**{trade['symbol']}** - {trade['verdict']}")
                    st.success(f"{trade['action']} at {trade.get('entry', trade.get('exit'))} → Now {trade.get('current')} ({trade.get('gain', trade.get('avoided'))})")
                    st.caption(trade['reasoning'])
        
        with col2:
            if trade_analysis['bad_trades']:
                st.markdown("### ❌ Trades Needing Review")
                for trade in trade_analysis['bad_trades']:
                    st.markdown(f"**{trade['symbol']}** - {trade['verdict']}")
                    st.warning(f"{trade['action']} at {trade.get('entry', trade.get('exit'))} → Now {trade.get('current')} ({trade.get('loss', trade.get('missed'))})")
                    st.caption(trade['reasoning'])
        
        st.markdown("---")
    
    # Professional Advice Section
    st.markdown("## 💼 Professional Financial Advice")
    
    for advice in analysis['professional_advice']:
        st.markdown(f'<div class="suggestion-box">{advice}</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Position-Specific Recommendations
    if analysis['position_recommendations']:
        st.markdown("## 📋 Position-Specific Recommendations")
        
        for rec in analysis['position_recommendations']:
            with st.expander(f"**{rec['symbol']}** - {rec['current_pnl']} | Rating: {rec['rating']}"):
                for action in rec['actions']:
                    st.markdown(f"- {action}")
        
        st.markdown("---")
    
    # Risk Assessment
    st.markdown("## ⚠️ Risk Assessment")
    
    risk_assessment = analysis['risk_assessment']
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown(f"### {risk_assessment['risk_level']}")
        st.metric("Risk Score", f"{risk_assessment['risk_score']}/100")
    
    with col2:
        st.markdown(f"**Summary:** {risk_assessment['risk_summary']}")
        st.markdown("**Risk Factors:**")
        for factor in risk_assessment['risk_factors']:
            st.markdown(f"- {factor}")
    
    st.markdown("---")
    
    # AI Chatbot Section
    st.markdown("## 🤖 Ask Your Portfolio AI Advisor")
    st.markdown("*Chat with an AI that understands your portfolio and can answer investment questions*")
    
    # Set portfolio context for chatbot
    portfolio_chatbot.set_portfolio_context(portfolio_data, positions, analysis)
    
    # Initialize chat history in session state
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    # Display chat history
    if st.session_state.chat_history:
        st.markdown("### 💬 Conversation")
        for i, message in enumerate(st.session_state.chat_history):
            if message['role'] == 'user':
                st.markdown(f"**You:** {message['content']}")
            else:
                st.markdown(f"**AI Advisor:** {message['content']}")
            
            if i < len(st.session_state.chat_history) - 1:
                st.markdown("---")
    
    # Chat input
    col1, col2 = st.columns([5, 1])
    
    with col1:
        user_question = st.text_input(
            "Ask a question about your portfolio or investments:",
            key="chat_input",
            placeholder="e.g., 'Should I buy more AAPL?', 'Is my portfolio too risky?', 'What should I do with my cash?'"
        )
    
    with col2:
        send_button = st.button("Send", type="primary", use_container_width=True)
        clear_button = st.button("Clear Chat", use_container_width=True)
    
    # Handle send button
    if send_button and user_question:
        # Add user message to history
        st.session_state.chat_history.append({
            'role': 'user',
            'content': user_question
        })
        
        # Get AI response
        ai_response = portfolio_chatbot.chat(user_question, use_simple_ai=True)
        
        # Add AI response to history
        st.session_state.chat_history.append({
            'role': 'assistant',
            'content': ai_response
        })
        
        # Rerun to show new messages
        st.rerun()
    
    # Handle clear button
    if clear_button:
        st.session_state.chat_history = []
        portfolio_chatbot.clear_history()
        st.rerun()
    
    # Example questions
    if not st.session_state.chat_history:
        st.markdown("### 💡 Example Questions:")
        example_questions = [
            "How is my portfolio performing?",
            "What should I do with my cash?",
            "Is my portfolio too risky?",
            "Should I buy or sell now?",
            "Am I diversified enough?",
            "What about [your stock symbol]?"
        ]
        
        cols = st.columns(2)
        for i, question in enumerate(example_questions):
            with cols[i % 2]:
                if st.button(question, key=f"example_{i}"):
                    st.session_state.chat_history.append({
                        'role': 'user',
                        'content': question
                    })
                    ai_response = portfolio_chatbot.chat(question, use_simple_ai=True)
                    st.session_state.chat_history.append({
                        'role': 'assistant',
                        'content': ai_response
                    })
                    st.rerun()

# Footer
st.markdown("---")
st.markdown("**Note:** This dashboard is for portfolio review and strategy suggestions only. No automated trading is performed.")
st.markdown("*Last updated: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "*")
