"""
AI-Powered Strategy Advisor
Professional financial advisor with news integration and transaction analysis
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import requests
from dataclasses import dataclass

from trading_bot.fear_greed_index import FearGreedIndex
from trading_bot.simple_stock_fetcher import simple_fetcher

logger = logging.getLogger(__name__)

@dataclass
class TradeAnalysis:
    """Analysis of a recent trade"""
    symbol: str
    action: str  # 'buy' or 'sell'
    entry_price: float
    current_price: float
    pnl_percentage: float
    verdict: str  # 'Good', 'Bad', 'Neutral'
    reasoning: str

class AIStrategyAdvisor:
    """
    AI-Powered Financial Advisor
    Provides professional investment advice with:
    - Market news and trends analysis
    - Recent transaction performance review
    - Detailed actionable recommendations
    - Risk assessment and warnings
    """
    
    def __init__(self):
        self.fg_index = FearGreedIndex()
    
    def analyze_portfolio_comprehensive(
        self, 
        portfolio_data: Dict, 
        positions: List[Dict],
        recent_transactions: Optional[List[Dict]] = None
    ) -> Dict:
        """
        Comprehensive portfolio analysis with AI-powered insights
        """
        
        # Get Fear & Greed Index
        fg_data = self.fg_index.get_current_index()
        fear_greed_value = fg_data.get('value', 50)
        
        # Get market news and trends
        market_insights = self._get_market_insights(fear_greed_value)
        
        # Analyze recent transactions
        trade_analysis = self._analyze_recent_trades(recent_transactions, positions) if recent_transactions else None
        
        # Portfolio health metrics
        total_value = portfolio_data.get('total_value', 0)
        cash = portfolio_data.get('available_cash', 0)
        cash_ratio = (cash / total_value * 100) if total_value > 0 else 0
        
        # Position analysis
        position_count = len(positions)
        total_position_value = sum([p.get('value', 0) for p in positions])
        
        # Sector diversification
        sectors = {}
        for pos in positions:
            sector = pos.get('sector', 'Unknown')
            sectors[sector] = sectors.get(sector, 0) + pos.get('value', 0)
        
        # Generate professional advice
        professional_advice = self._generate_professional_advice(
            portfolio_data, positions, fear_greed_value, 
            cash_ratio, sectors, market_insights
        )
        
        # Position-specific recommendations
        position_recommendations = self._analyze_individual_positions(
            positions, fear_greed_value, market_insights
        )
        
        # Risk assessment
        risk_assessment = self._assess_portfolio_risk(
            positions, cash_ratio, sectors, fear_greed_value
        )
        
        return {
            'market_insights': market_insights,
            'trade_analysis': trade_analysis,
            'professional_advice': professional_advice,
            'position_recommendations': position_recommendations,
            'risk_assessment': risk_assessment,
            'portfolio_score': self._calculate_portfolio_score(
                cash_ratio, position_count, sectors, fear_greed_value
            ),
            'fear_greed_value': fear_greed_value,
            'fear_greed_classification': fg_data.get('classification', 'Neutral')
        }
    
    def _get_market_insights(self, fear_greed_value: int) -> Dict:
        """
        Get current market insights including trends and concerns
        """
        insights = {
            'current_sentiment': self._interpret_sentiment(fear_greed_value),
            'market_trends': self._get_market_trends(),
            'sector_rotation': self._get_sector_insights(fear_greed_value),
            'key_concerns': self._get_market_concerns(fear_greed_value),
            'opportunities': self._identify_opportunities(fear_greed_value)
        }
        
        return insights
    
    def _interpret_sentiment(self, fear_greed_value: int) -> str:
        """Interpret market sentiment with context"""
        if fear_greed_value <= 25:
            return ("🔴 **EXTREME FEAR** - Market is in panic mode. Historically, this has been "
                   "an excellent time for long-term investors to accumulate quality stocks at "
                   "discounted prices. However, ensure you have sufficient cash reserves and "
                   "emotional discipline to handle further volatility.")
        elif fear_greed_value <= 45:
            return ("🟠 **FEAR** - Market participants are nervous. This cautious environment "
                   "often presents good entry points for patient investors. Focus on companies "
                   "with strong fundamentals and competitive advantages.")
        elif fear_greed_value <= 55:
            return ("🟡 **NEUTRAL** - Market sentiment is balanced. This is a good time to "
                   "review your portfolio allocation, rebalance if needed, and stick to your "
                   "investment plan. Avoid emotional decisions.")
        elif fear_greed_value <= 75:
            return ("🟢 **GREED** - Market optimism is high. While this can continue, it's "
                   "important to be selective with new purchases. Consider taking partial "
                   "profits on positions that have appreciated significantly.")
        else:
            return ("🔴 **EXTREME GREED** - Market euphoria is dangerous. History shows that "
                   "extreme greed often precedes corrections. Consider raising cash levels, "
                   "taking profits on overextended positions, and avoiding FOMO purchases.")
    
    def _get_market_trends(self) -> List[str]:
        """Get current market trends (simplified - could integrate real news API)"""
        trends = [
            "📈 **AI & Technology**: Continued strong performance in AI-related stocks",
            "💰 **Interest Rates**: Fed policy remains a key driver of market direction",
            "🏭 **Manufacturing**: Economic data showing mixed signals",
            "🌍 **Global Markets**: International diversification becoming more important",
            "⚡ **Energy Transition**: Renewable energy and EV sectors showing volatility"
        ]
        return trends
    
    def _get_sector_insights(self, fear_greed_value: int) -> Dict:
        """Provide sector rotation insights based on market conditions"""
        if fear_greed_value < 35:  # Fear
            return {
                'defensive': "Consider: Healthcare, Consumer Staples, Utilities (defensive sectors)",
                'aggressive': "Opportunity: Quality growth stocks at discounted valuations",
                'avoid': "Speculative small-caps and unprofitable growth companies"
            }
        elif fear_greed_value > 70:  # Greed
            return {
                'defensive': "Rotate into: Value stocks, dividend payers, defensive sectors",
                'aggressive': "Take profits: High-flying tech and momentum stocks",
                'avoid': "Chasing recent winners and IPOs at inflated valuations"
            }
        else:  # Neutral
            return {
                'defensive': "Maintain: Balanced portfolio with mix of growth and value",
                'aggressive': "Selective: Focus on quality companies with reasonable valuations",
                'avoid': "Overconcentration in any single sector or theme"
            }
    
    def _get_market_concerns(self, fear_greed_value: int) -> List[str]:
        """Identify current market concerns"""
        concerns = []
        
        if fear_greed_value < 30:
            concerns.extend([
                "⚠️ **Recession Risk**: Market pricing in economic slowdown",
                "⚠️ **Volatility**: Expect continued market swings",
                "⚠️ **Liquidity**: Some stocks may see reduced trading volume"
            ])
        elif fear_greed_value > 75:
            concerns.extend([
                "⚠️ **Valuation Risk**: Many stocks trading above historical averages",
                "⚠️ **Complacency**: Low volatility may lead to sudden corrections",
                "⚠️ **Crowded Trades**: Popular stocks vulnerable to sharp reversals"
            ])
        else:
            concerns.extend([
                "⚠️ **Geopolitical Risks**: Monitor international developments",
                "⚠️ **Earnings Season**: Company results can drive volatility",
                "⚠️ **Economic Data**: Watch inflation and employment reports"
            ])
        
        return concerns
    
    def _identify_opportunities(self, fear_greed_value: int) -> List[str]:
        """Identify current market opportunities"""
        opportunities = []
        
        if fear_greed_value < 35:
            opportunities.extend([
                "✅ **Quality at Discount**: Blue-chip stocks at attractive valuations",
                "✅ **Dollar-Cost Averaging**: Excellent time to deploy cash gradually",
                "✅ **Long-term Positions**: Build positions in companies you want to own for years"
            ])
        elif fear_greed_value > 70:
            opportunities.extend([
                "✅ **Profit Taking**: Harvest gains from overextended positions",
                "✅ **Cash Building**: Raise cash for future opportunities",
                "✅ **Portfolio Cleanup**: Exit underperforming or thesis-broken positions"
            ])
        else:
            opportunities.extend([
                "✅ **Rebalancing**: Adjust portfolio to target allocations",
                "✅ **Research**: Time to research potential future investments",
                "✅ **Income**: Consider dividend-paying stocks for steady returns"
            ])
        
        return opportunities
    
    def _analyze_recent_trades(
        self, 
        transactions: List[Dict], 
        current_positions: List[Dict]
    ) -> Dict:
        """Analyze recent trades to identify good and bad decisions"""
        
        if not transactions:
            return {
                'good_trades': [],
                'bad_trades': [],
                'summary': "No recent transactions to analyze"
            }
        
        good_trades = []
        bad_trades = []
        neutral_trades = []
        
        # Analyze each transaction
        for txn in transactions[-10:]:  # Last 10 transactions
            symbol = txn.get('symbol')
            action = txn.get('action')  # 'buy' or 'sell'
            price = txn.get('price', 0)
            date = txn.get('date')
            
            # Get current price
            stock_info = simple_fetcher.get_stock_info(symbol)
            current_price = stock_info.get('current_price', price)
            
            if action == 'buy':
                pnl_pct = ((current_price - price) / price * 100) if price > 0 else 0
                
                if pnl_pct > 5:
                    good_trades.append({
                        'symbol': symbol,
                        'action': 'Bought',
                        'entry': f"${price:.2f}",
                        'current': f"${current_price:.2f}",
                        'gain': f"+{pnl_pct:.1f}%",
                        'verdict': "✅ Good Entry",
                        'reasoning': f"Stock up {pnl_pct:.1f}% since purchase. Well-timed buy."
                    })
                elif pnl_pct < -5:
                    bad_trades.append({
                        'symbol': symbol,
                        'action': 'Bought',
                        'entry': f"${price:.2f}",
                        'current': f"${current_price:.2f}",
                        'loss': f"{pnl_pct:.1f}%",
                        'verdict': "❌ Poor Entry",
                        'reasoning': f"Stock down {abs(pnl_pct):.1f}% since purchase. Consider if thesis still intact."
                    })
                else:
                    neutral_trades.append({
                        'symbol': symbol,
                        'pnl': pnl_pct
                    })
            
            elif action == 'sell':
                # Check if we sold too early or at good time
                pnl_since_sell = ((current_price - price) / price * 100) if price > 0 else 0
                
                if pnl_since_sell > 10:
                    bad_trades.append({
                        'symbol': symbol,
                        'action': 'Sold',
                        'exit': f"${price:.2f}",
                        'current': f"${current_price:.2f}",
                        'missed': f"+{pnl_since_sell:.1f}%",
                        'verdict': "❌ Sold Too Early",
                        'reasoning': f"Stock up {pnl_since_sell:.1f}% since sale. Left gains on table."
                    })
                elif pnl_since_sell < -5:
                    good_trades.append({
                        'symbol': symbol,
                        'action': 'Sold',
                        'exit': f"${price:.2f}",
                        'current': f"${current_price:.2f}",
                        'avoided': f"{pnl_since_sell:.1f}%",
                        'verdict': "✅ Good Exit",
                        'reasoning': f"Stock down {abs(pnl_since_sell):.1f}% since sale. Avoided losses."
                    })
        
        # Generate summary
        total_analyzed = len(good_trades) + len(bad_trades) + len(neutral_trades)
        summary = f"Analyzed {total_analyzed} recent trades: {len(good_trades)} good, {len(bad_trades)} need review"
        
        return {
            'good_trades': good_trades,
            'bad_trades': bad_trades,
            'summary': summary,
            'win_rate': (len(good_trades) / total_analyzed * 100) if total_analyzed > 0 else 0
        }
    
    def _generate_professional_advice(
        self,
        portfolio_data: Dict,
        positions: List[Dict],
        fear_greed_value: int,
        cash_ratio: float,
        sectors: Dict,
        market_insights: Dict
    ) -> List[str]:
        """Generate professional financial advice"""
        
        advice = []
        
        # Cash management advice
        if cash_ratio < 10 and fear_greed_value > 70:
            advice.append(
                "💰 **Increase Cash Position**: Your cash ratio is low during a period of market greed. "
                "Consider taking partial profits to build a 15-20% cash cushion for future opportunities."
            )
        elif cash_ratio > 30 and fear_greed_value < 35:
            advice.append(
                "💰 **Deploy Cash Gradually**: You have significant cash during a fearful market. "
                "This is an excellent opportunity to dollar-cost average into quality positions over the next 4-8 weeks."
            )
        elif cash_ratio < 5:
            advice.append(
                "⚠️ **Cash Reserve Critical**: You're nearly fully invested. Maintain at least 10-15% cash "
                "for emergencies and opportunities. Consider trimming positions with large gains."
            )
        
        # Diversification advice
        if len(sectors) == 1:
            advice.append(
                "🎯 **Diversification Needed**: Your portfolio is concentrated in a single sector. "
                "This increases risk significantly. Consider adding positions in 2-3 different sectors "
                "to reduce volatility and improve risk-adjusted returns."
            )
        elif len(sectors) > 0:
            max_sector = max(sectors.items(), key=lambda x: x[1])
            sector_concentration = (max_sector[1] / sum(sectors.values()) * 100)
            if sector_concentration > 40:
                advice.append(
                    f"⚠️ **Sector Concentration Risk**: {max_sector[0]} represents {sector_concentration:.0f}% "
                    f"of your portfolio. Consider reducing to under 30% to improve diversification."
                )
        
        # Position count advice
        position_count = len(positions)
        if position_count < 5:
            advice.append(
                "📊 **Increase Diversification**: With fewer than 5 positions, you're taking on significant "
                "company-specific risk. Consider building a portfolio of 8-12 quality companies across different sectors."
            )
        elif position_count > 20:
            advice.append(
                "📊 **Simplify Portfolio**: Managing 20+ positions is challenging and may lead to "
                "over-diversification (\"diworsification\"). Consider consolidating into your highest-conviction ideas."
            )
        
        # Market-specific advice based on Fear & Greed
        if fear_greed_value < 25:
            advice.append(
                "🎯 **Contrarian Opportunity**: Extreme fear creates the best long-term buying opportunities. "
                "Focus on companies with: (1) Strong balance sheets, (2) Competitive advantages, "
                "(3) Consistent cash flow. Avoid speculative or unprofitable companies."
            )
        elif fear_greed_value > 80:
            advice.append(
                "⚠️ **Exercise Caution**: Extreme greed often precedes corrections. "
                "Recommended actions: (1) Take partial profits on positions up >50%, "
                "(2) Tighten stop losses, (3) Avoid new purchases unless deeply undervalued, "
                "(4) Build cash reserves for the inevitable pullback."
            )
        
        # Performance-based advice
        if positions:
            avg_pnl = sum([p.get('pnl_percentage', 0) for p in positions]) / len(positions)
            if avg_pnl > 20:
                advice.append(
                    "🎉 **Strong Performance**: Your portfolio is performing well. Remember to: "
                    "(1) Rebalance winners back to target allocation, (2) Don't get overconfident, "
                    "(3) Stick to your investment process, (4) Consider tax implications before selling."
                )
            elif avg_pnl < -15:
                advice.append(
                    "🔍 **Portfolio Review Needed**: Significant underperformance requires analysis. "
                    "For each position, ask: (1) Has the investment thesis changed? "
                    "(2) Is this temporary or permanent impairment? (3) Should I add, hold, or exit? "
                    "Don't hold losers out of hope - make rational decisions."
                )
        
        return advice
    
    def _analyze_individual_positions(
        self,
        positions: List[Dict],
        fear_greed_value: int,
        market_insights: Dict
    ) -> List[Dict]:
        """Analyze each position and provide specific recommendations"""
        
        recommendations = []
        
        for pos in positions:
            symbol = pos.get('symbol')
            pnl_pct = pos.get('pnl_percentage', 0)
            value = pos.get('value', 0)
            
            rec = {
                'symbol': symbol,
                'current_pnl': f"{pnl_pct:+.1f}%",
                'actions': [],
                'rating': ''
            }
            
            # Analyze based on P&L and market conditions
            if pnl_pct > 30:
                if fear_greed_value > 70:
                    rec['actions'].append("🎯 Consider taking 25-50% profits - stock up significantly in greedy market")
                    rec['rating'] = "Take Profits"
                else:
                    rec['actions'].append("✅ Let winners run - strong performer in reasonable market")
                    rec['rating'] = "Hold"
            
            elif pnl_pct > 15:
                rec['actions'].append("✅ Solid performer - maintain position")
                rec['rating'] = "Hold"
            
            elif -10 < pnl_pct < 5:
                rec['actions'].append("➡️ Neutral position - monitor for breakout or breakdown")
                rec['rating'] = "Hold/Monitor"
            
            elif pnl_pct < -20:
                rec['actions'].append("⚠️ Significant loss - review investment thesis")
                rec['actions'].append("❓ Ask: Has anything fundamentally changed?")
                if fear_greed_value < 35:
                    rec['actions'].append("💡 If thesis intact, fearful market may offer averaging down opportunity")
                rec['rating'] = "Review Required"
            
            elif pnl_pct < -10:
                rec['actions'].append("⚠️ Underperforming - set stop loss at -25% if not already set")
                rec['rating'] = "Watch Closely"
            
            recommendations.append(rec)
        
        return recommendations
    
    def _assess_portfolio_risk(
        self,
        positions: List[Dict],
        cash_ratio: float,
        sectors: Dict,
        fear_greed_value: int
    ) -> Dict:
        """Comprehensive risk assessment"""
        
        risk_factors = []
        risk_score = 0  # 0-100, higher = more risk
        
        # Cash ratio risk
        if cash_ratio < 5:
            risk_factors.append("❌ Very low cash reserves (<5%)")
            risk_score += 20
        elif cash_ratio < 10:
            risk_factors.append("⚠️ Low cash reserves (<10%)")
            risk_score += 10
        
        # Concentration risk
        if len(positions) < 5:
            risk_factors.append("❌ High concentration risk (<5 positions)")
            risk_score += 25
        elif len(positions) < 8:
            risk_factors.append("⚠️ Moderate concentration risk (<8 positions)")
            risk_score += 15
        
        # Sector concentration
        if sectors:
            max_sector_pct = max(sectors.values()) / sum(sectors.values()) * 100
            if max_sector_pct > 50:
                risk_factors.append(f"❌ Extreme sector concentration ({max_sector_pct:.0f}% in one sector)")
                risk_score += 20
            elif max_sector_pct > 40:
                risk_factors.append(f"⚠️ High sector concentration ({max_sector_pct:.0f}% in one sector)")
                risk_score += 10
        
        # Market timing risk
        if fear_greed_value > 80 and cash_ratio < 15:
            risk_factors.append("❌ Fully invested during extreme greed - vulnerable to correction")
            risk_score += 25
        elif fear_greed_value > 70 and cash_ratio < 10:
            risk_factors.append("⚠️ Low cash during greedy market - limited downside protection")
            risk_score += 15
        
        # Position-specific risks
        if positions:
            large_losses = [p for p in positions if p.get('pnl_percentage', 0) < -20]
            if len(large_losses) > len(positions) * 0.3:
                risk_factors.append(f"❌ Multiple positions with large losses ({len(large_losses)} positions down >20%)")
                risk_score += 20
        
        # Risk level classification
        if risk_score < 20:
            risk_level = "🟢 LOW RISK"
            risk_summary = "Portfolio is well-positioned with good diversification and risk management"
        elif risk_score < 40:
            risk_level = "🟡 MODERATE RISK"
            risk_summary = "Portfolio has some risk factors that should be addressed"
        elif risk_score < 60:
            risk_level = "🟠 ELEVATED RISK"
            risk_summary = "Portfolio has significant risk factors requiring immediate attention"
        else:
            risk_level = "🔴 HIGH RISK"
            risk_summary = "Portfolio is dangerously positioned - take corrective action immediately"
        
        return {
            'risk_level': risk_level,
            'risk_score': risk_score,
            'risk_summary': risk_summary,
            'risk_factors': risk_factors if risk_factors else ["✅ No major risk factors identified"]
        }
    
    def _calculate_portfolio_score(
        self,
        cash_ratio: float,
        position_count: int,
        sectors: Dict,
        fear_greed_value: int
    ) -> int:
        """Calculate overall portfolio health score (0-100)"""
        
        score = 50  # Start at neutral
        
        # Cash ratio scoring
        if 15 <= cash_ratio <= 25:
            score += 15  # Ideal cash range
        elif 10 <= cash_ratio < 15 or 25 < cash_ratio <= 30:
            score += 10  # Good cash range
        elif cash_ratio < 5 or cash_ratio > 40:
            score -= 15  # Poor cash management
        
        # Position count scoring
        if 8 <= position_count <= 15:
            score += 15  # Ideal diversification
        elif 5 <= position_count < 8 or 15 < position_count <= 20:
            score += 10  # Acceptable diversification
        elif position_count < 5 or position_count > 25:
            score -= 15  # Poor diversification
        
        # Sector diversification scoring
        if len(sectors) >= 4:
            score += 15  # Good sector diversity
        elif len(sectors) >= 3:
            score += 10
        elif len(sectors) <= 1:
            score -= 15  # Poor sector diversity
        
        # Market timing bonus/penalty
        if fear_greed_value < 30 and cash_ratio > 15:
            score += 10  # Good position for fearful market
        elif fear_greed_value > 75 and cash_ratio < 10:
            score -= 10  # Risky position for greedy market
        
        return max(0, min(100, score))

# Global instance
ai_advisor = AIStrategyAdvisor()
