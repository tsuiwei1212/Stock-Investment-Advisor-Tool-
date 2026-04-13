"""
AI-Powered Strategy Advisor
Provides intelligent portfolio suggestions based on multiple factors
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import pandas as pd

logger = logging.getLogger(__name__)

class StrategyAdvisor:
    """
    Provides portfolio strategy suggestions based on:
    - Fear & Greed Index
    - Portfolio composition
    - Market conditions
    - Valuation metrics
    - Risk factors
    """
    
    def __init__(self):
        self.min_positions = 5  # Diversification minimum
        self.max_positions = 15  # Diversification maximum
        self.target_cash_ratio = 0.20  # 20% cash target
    
    def analyze_portfolio(self, portfolio_data: Dict, positions: List[Dict], 
                         fear_greed_index: int, market_data: Dict = None) -> Dict:
        """
        Comprehensive portfolio analysis with actionable suggestions
        
        Args:
            portfolio_data: Total value, cash, etc.
            positions: List of current positions
            fear_greed_index: Current Fear & Greed Index (0-100)
            market_data: Optional market conditions data
            
        Returns:
            Dictionary with analysis and suggestions
        """
        
        suggestions = {
            'overall_rating': '',
            'market_sentiment': '',
            'portfolio_health': '',
            'action_items': [],
            'buy_suggestions': [],
            'sell_suggestions': [],
            'rebalance_suggestions': [],
            'risk_warnings': [],
            'opportunities': []
        }
        
        # 1. Analyze Market Sentiment (Fear & Greed Index)
        sentiment_analysis = self._analyze_market_sentiment(fear_greed_index)
        suggestions['market_sentiment'] = sentiment_analysis
        
        # 2. Analyze Portfolio Health
        health_analysis = self._analyze_portfolio_health(portfolio_data, positions)
        suggestions['portfolio_health'] = health_analysis['summary']
        suggestions['risk_warnings'].extend(health_analysis['warnings'])
        
        # 3. Diversification Analysis
        diversification = self._analyze_diversification(positions)
        suggestions['action_items'].extend(diversification['actions'])
        
        # 4. Cash Position Analysis
        cash_analysis = self._analyze_cash_position(portfolio_data, fear_greed_index)
        suggestions['action_items'].extend(cash_analysis['actions'])
        
        # 5. Position-Specific Recommendations
        position_recs = self._analyze_positions(positions, fear_greed_index)
        suggestions['sell_suggestions'].extend(position_recs['sells'])
        suggestions['buy_suggestions'].extend(position_recs['buys'])
        
        # 6. Market Timing Recommendations
        timing_recs = self._market_timing_recommendations(fear_greed_index, portfolio_data)
        suggestions['opportunities'].extend(timing_recs)
        
        # 7. Overall Rating
        suggestions['overall_rating'] = self._calculate_overall_rating(
            fear_greed_index, health_analysis, diversification, cash_analysis
        )
        
        return suggestions
    
    def _analyze_market_sentiment(self, fear_greed_index: int) -> str:
        """Analyze market sentiment based on Fear & Greed Index"""
        if fear_greed_index < 25:
            return "🔴 EXTREME FEAR - Excellent buying opportunity for long-term investors. Market panic creates value."
        elif fear_greed_index < 45:
            return "🟡 FEAR - Good time to accumulate quality positions. Market is cautious."
        elif fear_greed_index < 55:
            return "🟢 NEUTRAL - Balanced market. Focus on fundamentals and valuation."
        elif fear_greed_index < 75:
            return "🟠 GREED - Market is optimistic. Be selective and consider taking profits."
        else:
            return "🔴 EXTREME GREED - High risk of correction. Consider reducing exposure and securing profits."
    
    def _analyze_portfolio_health(self, portfolio_data: Dict, positions: List[Dict]) -> Dict:
        """Analyze overall portfolio health"""
        warnings = []
        
        total_value = portfolio_data.get('total_value', 0)
        cash = portfolio_data.get('available_cash', 0)
        
        if total_value == 0:
            return {
                'summary': '⚠️ Portfolio is empty. Start building positions.',
                'warnings': ['No positions in portfolio']
            }
        
        # Calculate metrics
        cash_ratio = cash / total_value if total_value > 0 else 0
        num_positions = len(positions)
        
        # Analyze concentration risk
        if positions:
            position_values = [p.get('value', 0) for p in positions]
            total_invested = sum(position_values)
            
            if total_invested > 0:
                max_position_pct = max(position_values) / total_invested
                
                if max_position_pct > 0.25:
                    warnings.append(f"⚠️ Over-concentrated: Largest position is {max_position_pct*100:.1f}% of portfolio")
        
        # Cash ratio check
        if cash_ratio < 0.10:
            warnings.append("⚠️ Low cash reserves. Consider taking some profits to rebuild cash position.")
        elif cash_ratio > 0.40:
            warnings.append("⚠️ High cash position. Missing potential returns. Consider deploying capital.")
        
        # Position count check
        if num_positions < 5:
            warnings.append("⚠️ Under-diversified. Consider adding more positions (target: 5-15 stocks).")
        elif num_positions > 20:
            warnings.append("⚠️ Over-diversified. Too many positions may dilute returns.")
        
        # Summary
        if len(warnings) == 0:
            summary = "✅ Portfolio health is good. Well-balanced and diversified."
        elif len(warnings) <= 2:
            summary = "🟡 Portfolio health is fair. Some improvements recommended."
        else:
            summary = "🔴 Portfolio needs attention. Multiple issues identified."
        
        return {
            'summary': summary,
            'warnings': warnings
        }
    
    def _analyze_diversification(self, positions: List[Dict]) -> Dict:
        """Analyze portfolio diversification"""
        actions = []
        
        if not positions:
            actions.append("📊 Start with 3-5 quality stocks in different sectors")
            return {'actions': actions}
        
        # Sector analysis (if sector data available)
        sectors = {}
        for pos in positions:
            sector = pos.get('sector', 'Unknown')
            sectors[sector] = sectors.get(sector, 0) + 1
        
        # Check for sector concentration
        total_positions = len(positions)
        for sector, count in sectors.items():
            if count / total_positions > 0.40 and sector != 'Unknown':
                actions.append(f"⚠️ Over-exposed to {sector} sector ({count} positions). Consider diversifying.")
        
        # Position count recommendations
        if total_positions < 5:
            actions.append(f"📈 Add {5 - total_positions} more positions for better diversification")
        elif total_positions > 15:
            actions.append(f"📉 Consider consolidating positions. You have {total_positions} stocks (recommended: 5-15)")
        
        return {'actions': actions}
    
    def _analyze_cash_position(self, portfolio_data: Dict, fear_greed_index: int) -> Dict:
        """Analyze cash position and provide recommendations"""
        actions = []
        
        total_value = portfolio_data.get('total_value', 0)
        cash = portfolio_data.get('available_cash', 0)
        
        if total_value == 0:
            return {'actions': actions}
        
        cash_ratio = cash / total_value
        
        # Adjust target cash based on market sentiment
        if fear_greed_index < 30:
            # Extreme fear - lower cash target (buy opportunity)
            target = 0.10
            actions.append(f"💰 Market fear detected. Deploy cash into quality stocks. Current cash: {cash_ratio*100:.1f}%")
        elif fear_greed_index > 75:
            # Extreme greed - higher cash target (take profits)
            target = 0.30
            actions.append(f"💵 Market greed detected. Build cash reserves. Current cash: {cash_ratio*100:.1f}%")
        else:
            target = 0.20
        
        # Cash position recommendations
        if cash_ratio < target - 0.05:
            actions.append(f"📉 Consider taking profits to reach {target*100:.0f}% cash target (currently {cash_ratio*100:.1f}%)")
        elif cash_ratio > target + 0.10:
            actions.append(f"📈 Deploy excess cash into investments (currently {cash_ratio*100:.1f}%, target {target*100:.0f}%)")
        
        return {'actions': actions}
    
    def _analyze_positions(self, positions: List[Dict], fear_greed_index: int) -> Dict:
        """Analyze individual positions for buy/sell recommendations"""
        sells = []
        buys = []
        
        for pos in positions:
            symbol = pos.get('symbol', 'Unknown')
            pnl_pct = pos.get('pnl_percentage', 0)
            holding_days = pos.get('holding_days', 0)
            
            # Sell recommendations
            if pnl_pct > 30 and fear_greed_index > 70:
                sells.append(f"🎯 {symbol}: Up {pnl_pct:.1f}% + market greed. Consider taking profits.")
            elif pnl_pct < -15:
                sells.append(f"⚠️ {symbol}: Down {pnl_pct:.1f}%. Review fundamentals or cut losses.")
            
            # Buy recommendations (add to position)
            if pnl_pct > 0 and pnl_pct < 10 and fear_greed_index < 40:
                buys.append(f"📈 {symbol}: Profitable position + market fear. Consider adding to position.")
        
        return {'sells': sells, 'buys': buys}
    
    def _market_timing_recommendations(self, fear_greed_index: int, portfolio_data: Dict) -> List[str]:
        """Provide market timing-based opportunities"""
        opportunities = []
        
        cash = portfolio_data.get('available_cash', 0)
        
        if fear_greed_index < 25 and cash > 1000:
            opportunities.append("🚀 STRONG BUY SIGNAL: Extreme fear + available cash. Excellent long-term entry point.")
        elif fear_greed_index < 40 and cash > 1000:
            opportunities.append("📊 BUY SIGNAL: Market fear creates opportunity. Consider deploying capital gradually.")
        elif fear_greed_index > 75:
            opportunities.append("⚠️ CAUTION: Extreme greed. Avoid FOMO. Wait for better entry points or take profits.")
        elif fear_greed_index > 60:
            opportunities.append("🟡 NEUTRAL: Market optimism. Be selective. Focus on quality and valuation.")
        
        return opportunities
    
    def _calculate_overall_rating(self, fear_greed_index: int, health_analysis: Dict, 
                                  diversification: Dict, cash_analysis: Dict) -> str:
        """Calculate overall portfolio rating"""
        
        warnings_count = len(health_analysis.get('warnings', []))
        div_actions = len(diversification.get('actions', []))
        
        # Score based on issues
        score = 100
        score -= warnings_count * 15
        score -= div_actions * 10
        
        # Adjust for market conditions
        if fear_greed_index < 30:
            rating_text = "🟢 ACCUMULATION PHASE"
        elif fear_greed_index > 75:
            rating_text = "🔴 DISTRIBUTION PHASE"
        else:
            rating_text = "🟡 NEUTRAL PHASE"
        
        # Overall health
        if score >= 80:
            health = "Excellent"
        elif score >= 60:
            health = "Good"
        elif score >= 40:
            health = "Fair"
        else:
            health = "Needs Improvement"
        
        return f"{rating_text} | Portfolio Health: {health} ({score}/100)"

# Global instance
strategy_advisor = StrategyAdvisor()
