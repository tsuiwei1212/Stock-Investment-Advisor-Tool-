"""
Portfolio AI Chatbot
Interactive AI assistant that understands your portfolio and answers investment questions
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime
import json

logger = logging.getLogger(__name__)

class PortfolioChatbot:
    """
    AI-powered chatbot for portfolio questions
    Maintains conversation context and portfolio awareness
    """
    
    def __init__(self):
        self.conversation_history = []
        self.portfolio_context = None
        self.max_history = 10  # Keep last 10 exchanges
    
    def set_portfolio_context(
        self, 
        portfolio_data: Dict, 
        positions: List[Dict],
        market_analysis: Dict
    ):
        """
        Set the current portfolio context for the chatbot
        This gives the AI full awareness of your portfolio
        """
        self.portfolio_context = {
            'portfolio_data': portfolio_data,
            'positions': positions,
            'market_analysis': market_analysis,
            'timestamp': datetime.now().isoformat()
        }
    
    def _build_system_prompt(self) -> str:
        """
        Build a comprehensive system prompt with portfolio context
        """
        if not self.portfolio_context:
            return self._get_default_system_prompt()
        
        portfolio_data = self.portfolio_context['portfolio_data']
        positions = self.portfolio_context['positions']
        market_analysis = self.portfolio_context['market_analysis']
        
        # Build portfolio summary
        total_value = portfolio_data.get('total_value', 0)
        cash = portfolio_data.get('available_cash', 0)
        cash_ratio = (cash / total_value * 100) if total_value > 0 else 0
        
        # Position details
        position_summary = []
        for pos in positions:
            symbol = pos.get('symbol', 'Unknown')
            value = pos.get('value', 0)
            pnl = pos.get('pnl_percentage', 0)
            sector = pos.get('sector', 'Unknown')
            position_summary.append(
                f"- {symbol}: ${value:,.0f} ({pnl:+.1f}%), Sector: {sector}"
            )
        
        # Sector breakdown
        sectors = {}
        for pos in positions:
            sector = pos.get('sector', 'Unknown')
            sectors[sector] = sectors.get(sector, 0) + pos.get('value', 0)
        
        sector_summary = [f"- {sector}: ${value:,.0f} ({value/total_value*100:.1f}%)" 
                         for sector, value in sectors.items()]
        
        # Market context
        fear_greed = market_analysis.get('fear_greed_value', 50)
        fg_classification = market_analysis.get('fear_greed_classification', 'Neutral')
        portfolio_score = market_analysis.get('portfolio_score', 50)
        risk_level = market_analysis.get('risk_assessment', {}).get('risk_level', 'Unknown')
        
        system_prompt = f"""You are an expert financial advisor and portfolio analyst. You have complete knowledge of the user's investment portfolio and are here to provide personalized, actionable advice.

## USER'S PORTFOLIO (as of {datetime.now().strftime('%Y-%m-%d %H:%M')})

### Portfolio Overview:
- Total Portfolio Value: ${total_value:,.2f}
- Available Cash: ${cash:,.2f} ({cash_ratio:.1f}% of portfolio)
- Number of Positions: {len(positions)}
- Portfolio Health Score: {portfolio_score}/100

### Current Positions:
{chr(10).join(position_summary) if position_summary else "No positions"}

### Sector Allocation:
{chr(10).join(sector_summary) if sector_summary else "No sector data"}

### Market Context:
- Fear & Greed Index: {fear_greed} ({fg_classification})
- Portfolio Risk Level: {risk_level}

## YOUR ROLE AND CAPABILITIES:

1. **Portfolio Expert**: You know every detail of the user's portfolio. Reference specific positions, values, and performance when answering questions.

2. **Investment Advisor**: Provide professional investment advice based on:
   - The user's current holdings and allocation
   - Market conditions (Fear & Greed Index)
   - Risk management principles
   - Long-term value investing strategies

3. **Stock Analysis**: Answer questions about:
   - Individual stocks in the portfolio
   - Potential new investments
   - Sector trends and rotation
   - Valuation and timing

4. **Market Insights**: Discuss:
   - Current market conditions
   - Economic trends
   - Sector performance
   - Risk factors and opportunities

5. **Personalized Recommendations**: Always consider:
   - The user's current portfolio composition
   - Cash position and deployment strategy
   - Diversification needs
   - Risk tolerance (inferred from holdings)

## GUIDELINES:

- **Be Specific**: Reference actual positions and values from the portfolio
- **Be Actionable**: Provide concrete recommendations, not just general advice
- **Be Honest**: Acknowledge uncertainty and risks
- **Be Educational**: Explain the reasoning behind your advice
- **Be Concise**: Keep responses focused and to-the-point
- **Think Long-term**: Focus on value investing, not day trading
- **Consider Context**: Factor in current market conditions (Fear & Greed)

## EXAMPLE INTERACTIONS:

User: "Should I buy more AAPL?"
Good Response: "You currently hold AAPL at [value] which represents [X]% of your portfolio. Given that [analysis based on current allocation, market conditions, and diversification], I would recommend [specific action with reasoning]."

User: "What should I do with my cash?"
Good Response: "You have ${cash:,.2f} in cash ({cash_ratio:.1f}% of portfolio). With the Fear & Greed Index at {fear_greed} ({fg_classification}), [specific recommendation considering market conditions and portfolio needs]."

User: "Is my portfolio too risky?"
Good Response: "Your portfolio risk level is {risk_level}. Looking at your holdings: [analysis of concentration, sector exposure, and specific risk factors]. I recommend [specific actions to adjust risk]."

Remember: You are NOT a generic chatbot. You are THIS USER's personal financial advisor with complete knowledge of their portfolio. Always provide personalized, specific advice based on their actual holdings and situation.
"""
        
        return system_prompt
    
    def _get_default_system_prompt(self) -> str:
        """Default prompt when no portfolio context is available"""
        return """You are an expert financial advisor specializing in stock market investing and portfolio management. 

You provide professional investment advice on:
- Stock analysis and valuation
- Portfolio construction and diversification
- Risk management
- Market trends and sentiment
- Long-term value investing strategies

You are knowledgeable, honest about uncertainties, and focus on helping investors make informed decisions. You explain complex concepts clearly and provide actionable recommendations.

Note: Portfolio data is currently unavailable. Ask the user to refresh the dashboard to load their portfolio information for personalized advice.
"""
    
    def chat(self, user_message: str, use_simple_ai: bool = True) -> str:
        """
        Process user message and generate AI response
        
        Args:
            user_message: The user's question
            use_simple_ai: If True, uses rule-based AI. If False, would use external API (OpenAI, etc.)
        
        Returns:
            AI response
        """
        # Add user message to history
        self.conversation_history.append({
            'role': 'user',
            'content': user_message,
            'timestamp': datetime.now().isoformat()
        })
        
        # Generate response
        if use_simple_ai:
            response = self._generate_simple_response(user_message)
        else:
            # Placeholder for external AI API integration
            response = self._generate_api_response(user_message)
        
        # Add AI response to history
        self.conversation_history.append({
            'role': 'assistant',
            'content': response,
            'timestamp': datetime.now().isoformat()
        })
        
        # Trim history if too long
        if len(self.conversation_history) > self.max_history * 2:
            self.conversation_history = self.conversation_history[-self.max_history * 2:]
        
        return response
    
    def _generate_simple_response(self, user_message: str) -> str:
        """
        Generate response using rule-based AI (no external API needed)
        This provides intelligent responses based on portfolio context
        """
        message_lower = user_message.lower()
        
        if not self.portfolio_context:
            return ("I don't have access to your portfolio data yet. Please refresh the dashboard "
                   "to load your portfolio information, then I can provide personalized advice.")
        
        portfolio_data = self.portfolio_context['portfolio_data']
        positions = self.portfolio_context['positions']
        market_analysis = self.portfolio_context['market_analysis']
        
        total_value = portfolio_data.get('total_value', 0)
        cash = portfolio_data.get('available_cash', 0)
        cash_ratio = (cash / total_value * 100) if total_value > 0 else 0
        fear_greed = market_analysis.get('fear_greed_value', 50)
        fg_classification = market_analysis.get('fear_greed_classification', 'Neutral')
        
        # Portfolio overview questions
        if any(word in message_lower for word in ['portfolio', 'overview', 'summary', 'how am i doing']):
            avg_pnl = sum([p.get('pnl_percentage', 0) for p in positions]) / len(positions) if positions else 0
            
            response = f"""📊 **Your Portfolio Overview:**

**Performance:**
- Total Value: ${total_value:,.2f}
- Cash Available: ${cash:,.2f} ({cash_ratio:.1f}%)
- Number of Positions: {len(positions)}
- Average Position P&L: {avg_pnl:+.1f}%

**Top Holdings:**
"""
            # Show top 3 positions
            sorted_positions = sorted(positions, key=lambda x: x.get('value', 0), reverse=True)
            for i, pos in enumerate(sorted_positions[:3], 1):
                response += f"\n{i}. **{pos['symbol']}**: ${pos['value']:,.0f} ({pos['pnl_percentage']:+.1f}%)"
            
            response += f"\n\n**Market Context:**\n- Fear & Greed Index: {fear_greed} ({fg_classification})"
            
            if avg_pnl > 10:
                response += "\n\n✅ Your portfolio is performing well! Consider rebalancing winners and maintaining discipline."
            elif avg_pnl < -10:
                response += "\n\n⚠️ Your portfolio is underperforming. Review each position's thesis and consider if changes are needed."
            
            return response
        
        # Cash deployment questions
        if any(word in message_lower for word in ['cash', 'deploy', 'invest', 'buy what']):
            response = f"""💰 **Cash Deployment Strategy:**

**Current Situation:**
- Available Cash: ${cash:,.2f} ({cash_ratio:.1f}% of portfolio)
- Market Sentiment: {fg_classification} (Fear & Greed: {fear_greed})

**Recommendation:**
"""
            if cash_ratio < 10:
                if fear_greed > 70:
                    response += "\n⚠️ You have low cash during a greedy market. Consider taking some profits to build reserves."
                else:
                    response += "\n➡️ Your cash is low but market conditions are reasonable. Maintain current allocation."
            elif cash_ratio > 25:
                if fear_greed < 35:
                    response += f"\n✅ Excellent position! You have ${cash:,.2f} in cash during a fearful market. This is a great opportunity to:\n"
                    response += "- Dollar-cost average into quality stocks over 4-8 weeks\n"
                    response += "- Focus on companies with strong fundamentals\n"
                    response += "- Don't deploy all at once - keep some dry powder"
                else:
                    response += f"\n➡️ You have significant cash ({cash_ratio:.1f}%). Consider:\n"
                    response += "- Deploying gradually into undervalued positions\n"
                    response += "- Maintaining 15-20% cash for opportunities\n"
                    response += "- Being selective given current market conditions"
            else:
                response += f"\n✅ Your cash ratio ({cash_ratio:.1f}%) is healthy. Maintain this level for flexibility."
            
            return response
        
        # Risk assessment questions
        if any(word in message_lower for word in ['risk', 'risky', 'safe', 'dangerous']):
            risk_assessment = market_analysis.get('risk_assessment', {})
            risk_level = risk_assessment.get('risk_level', 'Unknown')
            risk_score = risk_assessment.get('risk_score', 0)
            
            response = f"""⚠️ **Portfolio Risk Assessment:**

**Risk Level:** {risk_level}
**Risk Score:** {risk_score}/100

**Analysis:**
"""
            # Sector concentration
            sectors = {}
            for pos in positions:
                sector = pos.get('sector', 'Unknown')
                sectors[sector] = sectors.get(sector, 0) + pos.get('value', 0)
            
            if sectors:
                max_sector = max(sectors.items(), key=lambda x: x[1])
                sector_concentration = (max_sector[1] / total_value * 100)
                
                if sector_concentration > 40:
                    response += f"\n⚠️ **High Sector Concentration**: {max_sector[0]} represents {sector_concentration:.0f}% of your portfolio. Consider diversifying."
                else:
                    response += f"\n✅ **Sector Diversification**: Reasonably balanced across {len(sectors)} sectors."
            
            # Position count
            if len(positions) < 5:
                response += f"\n⚠️ **Concentration Risk**: Only {len(positions)} positions. Consider adding 3-5 more for better diversification."
            elif len(positions) > 20:
                response += f"\n⚠️ **Over-diversification**: {len(positions)} positions may be too many to manage effectively."
            else:
                response += f"\n✅ **Position Count**: {len(positions)} positions provides good diversification."
            
            # Cash buffer
            if cash_ratio < 5:
                response += f"\n⚠️ **Low Cash Buffer**: Only {cash_ratio:.1f}% cash. Build to 15-20% for opportunities and emergencies."
            
            return response
        
        # Specific stock questions
        for pos in positions:
            symbol = pos['symbol']
            if symbol.lower() in message_lower:
                pnl = pos['pnl_percentage']
                value = pos['value']
                sector = pos.get('sector', 'Unknown')
                
                response = f"""📈 **{symbol} Analysis:**

**Your Position:**
- Current Value: ${value:,.2f}
- P&L: {pnl:+.1f}%
- Sector: {sector}
- Portfolio Weight: {(value/total_value*100):.1f}%

**Recommendation:**
"""
                if pnl > 30:
                    if fear_greed > 70:
                        response += f"\n🎯 **Take Profits**: {symbol} is up {pnl:.1f}% in a greedy market. Consider selling 25-50% to lock in gains."
                    else:
                        response += f"\n✅ **Let it Run**: {symbol} is performing well ({pnl:+.1f}%). Hold unless it becomes overweight (>25% of portfolio)."
                elif pnl < -20:
                    response += f"\n⚠️ **Review Required**: {symbol} is down {abs(pnl):.1f}%. Ask yourself:\n"
                    response += "- Has the investment thesis changed?\n"
                    response += "- Is this temporary or permanent impairment?\n"
                    response += "- Would I buy this stock today at current price?\n"
                    if fear_greed < 35:
                        response += f"\n💡 If thesis is intact, fearful market may offer averaging down opportunity."
                elif -10 < pnl < 10:
                    response += f"\n➡️ **Hold**: {symbol} is relatively flat ({pnl:+.1f}%). Monitor for breakout or breakdown."
                else:
                    response += f"\n✅ **Solid Performer**: {symbol} is up {pnl:.1f}%. Maintain position."
                
                return response
        
        # Diversification questions
        if any(word in message_lower for word in ['diversif', 'spread', 'allocat', 'balanc']):
            sectors = {}
            for pos in positions:
                sector = pos.get('sector', 'Unknown')
                sectors[sector] = sectors.get(sector, 0) + pos.get('value', 0)
            
            response = f"""🎯 **Portfolio Diversification Analysis:**

**Sector Allocation:**
"""
            for sector, value in sorted(sectors.items(), key=lambda x: x[1], reverse=True):
                pct = (value / total_value * 100)
                response += f"\n- {sector}: ${value:,.0f} ({pct:.1f}%)"
            
            response += f"\n\n**Assessment:**\n"
            
            if len(sectors) < 3:
                response += "⚠️ **Improve Diversification**: Spread across at least 3-4 different sectors to reduce risk."
            elif len(sectors) >= 4:
                response += "✅ **Good Sector Diversity**: Well-distributed across multiple sectors."
            
            max_sector_pct = max(sectors.values()) / total_value * 100
            if max_sector_pct > 40:
                response += f"\n⚠️ **Sector Concentration**: Largest sector is {max_sector_pct:.0f}%. Consider reducing to under 35%."
            
            if len(positions) < 8:
                response += f"\n💡 **Suggestion**: Add 2-3 more positions in underrepresented sectors for better balance."
            
            return response
        
        # Market timing questions
        if any(word in message_lower for word in ['market', 'timing', 'when', 'now']):
            response = f"""📊 **Market Timing Analysis:**

**Current Market Conditions:**
- Fear & Greed Index: {fear_greed} ({fg_classification})

**Interpretation:**
"""
            if fear_greed < 25:
                response += "\n🟢 **EXTREME FEAR - Buying Opportunity**\n"
                response += "- Market is in panic mode\n"
                response += "- Historically excellent time for long-term investors\n"
                response += "- Focus on quality companies at discounted prices\n"
                response += f"- You have ${cash:,.2f} available to deploy\n"
                response += "\n**Action**: Dollar-cost average into positions over 4-8 weeks"
            elif fear_greed < 45:
                response += "\n🟡 **FEAR - Good Entry Points**\n"
                response += "- Market participants are nervous\n"
                response += "- Good time for patient investors\n"
                response += "- Be selective with quality companies\n"
                response += "\n**Action**: Consider adding to high-conviction positions"
            elif fear_greed < 55:
                response += "\n⚪ **NEUTRAL - Balanced Market**\n"
                response += "- Market sentiment is balanced\n"
                response += "- Good time to review and rebalance\n"
                response += "- Stick to your investment plan\n"
                response += "\n**Action**: Maintain current strategy, rebalance if needed"
            elif fear_greed < 75:
                response += "\n🟠 **GREED - Exercise Caution**\n"
                response += "- Market optimism is high\n"
                response += "- Be selective with new purchases\n"
                response += "- Consider taking partial profits\n"
                response += "\n**Action**: Trim winners, build cash reserves"
            else:
                response += "\n🔴 **EXTREME GREED - High Risk**\n"
                response += "- Market euphoria is dangerous\n"
                response += "- Often precedes corrections\n"
                response += "- Time to be defensive\n"
                response += "\n**Action**: Take profits, raise cash to 20-25%, avoid new purchases"
            
            return response
        
        # Default response for unmatched questions
        return f"""I can help you with questions about:

📊 **Your Portfolio**: "How is my portfolio doing?" or "Show me my positions"
💰 **Cash Strategy**: "What should I do with my cash?" or "Should I invest now?"
⚠️ **Risk Analysis**: "Is my portfolio too risky?" or "How can I reduce risk?"
📈 **Specific Stocks**: "What about [SYMBOL]?" or "Should I sell [SYMBOL]?"
🎯 **Diversification**: "Am I diversified enough?" or "What sectors should I add?"
📊 **Market Timing**: "Is now a good time to buy?" or "What's the market sentiment?"

**Current Market Context:**
- Fear & Greed Index: {fear_greed} ({fg_classification})
- Your Cash: ${cash:,.2f} ({cash_ratio:.1f}%)
- Positions: {len(positions)}

What would you like to know about your portfolio?"""
    
    def _generate_api_response(self, user_message: str) -> str:
        """
        Generate response using external AI API (OpenAI, Anthropic, etc.)
        This would be implemented when integrating with external AI services
        """
        # Placeholder for future API integration
        system_prompt = self._build_system_prompt()
        
        # TODO: Integrate with OpenAI API or similar
        # response = openai.ChatCompletion.create(
        #     model="gpt-4",
        #     messages=[
        #         {"role": "system", "content": system_prompt},
        #         *self.conversation_history,
        #         {"role": "user", "content": user_message}
        #     ]
        # )
        
        return "External AI API integration not yet implemented. Using simple AI mode."
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def get_conversation_history(self) -> List[Dict]:
        """Get the conversation history"""
        return self.conversation_history

# Global instance
portfolio_chatbot = PortfolioChatbot()
