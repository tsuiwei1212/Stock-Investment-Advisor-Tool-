"""
Robinhood Broker Module
Handles trading execution through Robinhood API
"""

import logging
import robin_stocks.robinhood as rh
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass

from config.settings import settings

logger = logging.getLogger(__name__)

@dataclass
class OrderResult:
    success: bool
    order_id: Optional[str]
    symbol: str
    quantity: float
    price: float
    message: str

class RobinhoodBroker:
    """Manages Robinhood trading operations"""
    
    def __init__(self):
        self.logged_in = False
        self.account_info = None
        
    def login(self) -> bool:
        """Login to Robinhood"""
        try:
            logger.info("Logging into Robinhood...")
            
            if settings.ROBINHOOD_MFA_CODE:
                login = rh.login(
                    username=settings.ROBINHOOD_USERNAME,
                    password=settings.ROBINHOOD_PASSWORD,
                    mfa_code=settings.ROBINHOOD_MFA_CODE
                )
            else:
                login = rh.login(
                    username=settings.ROBINHOOD_USERNAME,
                    password=settings.ROBINHOOD_PASSWORD
                )
            
            if login:
                self.logged_in = True
                self.account_info = rh.profiles.load_account_profile()
                logger.info("Successfully logged into Robinhood")
                return True
            else:
                logger.error("Failed to login to Robinhood")
                return False
                
        except Exception as e:
            logger.error(f"Error logging into Robinhood: {e}")
            return False
    
    def logout(self):
        """Logout from Robinhood"""
        try:
            rh.logout()
            self.logged_in = False
            logger.info("Logged out from Robinhood")
        except Exception as e:
            logger.error(f"Error logging out: {e}")
    
    def get_account_info(self) -> Dict:
        """Get account information"""
        try:
            if not self.logged_in:
                logger.warning("Not logged in to Robinhood")
                return {}
            
            profile = rh.profiles.load_account_profile()
            portfolio = rh.profiles.load_portfolio_profile()
            
            return {
                'account_number': profile.get('account_number', ''),
                'equity': float(portfolio.get('equity', 0)),
                'cash': float(portfolio.get('withdrawable_amount', 0)),
                'buying_power': float(portfolio.get('buying_power', 0)),
                'portfolio_value': float(portfolio.get('market_value', 0))
            }
            
        except Exception as e:
            logger.error(f"Error getting account info: {e}")
            return {}
    
    def get_positions(self) -> List[Dict]:
        """Get current positions"""
        try:
            if not self.logged_in:
                logger.warning("Not logged in to Robinhood")
                return []
            
            positions = rh.account.build_holdings()
            
            result = []
            for symbol, data in positions.items():
                result.append({
                    'symbol': symbol,
                    'quantity': float(data.get('quantity', 0)),
                    'average_buy_price': float(data.get('average_buy_price', 0)),
                    'current_price': float(data.get('price', 0)),
                    'equity': float(data.get('equity', 0)),
                    'percent_change': float(data.get('percent_change', 0)),
                    'equity_change': float(data.get('equity_change', 0))
                })
            
            return result
            
        except Exception as e:
            logger.error(f"Error getting positions: {e}")
            return []
    
    def get_stock_quote(self, symbol: str) -> Optional[Dict]:
        """Get stock quote"""
        try:
            quote = rh.stocks.get_latest_price(symbol, includeExtendedHours=True)
            
            if quote and len(quote) > 0:
                return {
                    'symbol': symbol,
                    'price': float(quote[0]),
                    'timestamp': datetime.now()
                }
            return None
            
        except Exception as e:
            logger.error(f"Error getting quote for {symbol}: {e}")
            return None
    
    def buy_stock(self, symbol: str, quantity: float, order_type: str = 'market') -> OrderResult:
        """Buy stock"""
        try:
            if not self.logged_in:
                return OrderResult(
                    success=False,
                    order_id=None,
                    symbol=symbol,
                    quantity=quantity,
                    price=0.0,
                    message="Not logged in to Robinhood"
                )
            
            logger.info(f"Placing BUY order: {quantity} shares of {symbol}")
            
            if order_type == 'market':
                order = rh.orders.order_buy_market(symbol, quantity)
            else:
                order = rh.orders.order_buy_limit(symbol, quantity, order_type)
            
            if order and order.get('id'):
                price = float(order.get('price', 0)) if order.get('price') else 0.0
                
                return OrderResult(
                    success=True,
                    order_id=order['id'],
                    symbol=symbol,
                    quantity=quantity,
                    price=price,
                    message=f"Buy order placed successfully"
                )
            else:
                return OrderResult(
                    success=False,
                    order_id=None,
                    symbol=symbol,
                    quantity=quantity,
                    price=0.0,
                    message="Order placement failed"
                )
                
        except Exception as e:
            logger.error(f"Error buying {symbol}: {e}")
            return OrderResult(
                success=False,
                order_id=None,
                symbol=symbol,
                quantity=quantity,
                price=0.0,
                message=str(e)
            )
    
    def sell_stock(self, symbol: str, quantity: float, order_type: str = 'market') -> OrderResult:
        """Sell stock"""
        try:
            if not self.logged_in:
                return OrderResult(
                    success=False,
                    order_id=None,
                    symbol=symbol,
                    quantity=quantity,
                    price=0.0,
                    message="Not logged in to Robinhood"
                )
            
            logger.info(f"Placing SELL order: {quantity} shares of {symbol}")
            
            if order_type == 'market':
                order = rh.orders.order_sell_market(symbol, quantity)
            else:
                order = rh.orders.order_sell_limit(symbol, quantity, order_type)
            
            if order and order.get('id'):
                price = float(order.get('price', 0)) if order.get('price') else 0.0
                
                return OrderResult(
                    success=True,
                    order_id=order['id'],
                    symbol=symbol,
                    quantity=quantity,
                    price=price,
                    message=f"Sell order placed successfully"
                )
            else:
                return OrderResult(
                    success=False,
                    order_id=None,
                    symbol=symbol,
                    quantity=quantity,
                    price=0.0,
                    message="Order placement failed"
                )
                
        except Exception as e:
            logger.error(f"Error selling {symbol}: {e}")
            return OrderResult(
                success=False,
                order_id=None,
                symbol=symbol,
                quantity=quantity,
                price=0.0,
                message=str(e)
            )
    
    def get_order_status(self, order_id: str) -> Optional[Dict]:
        """Get order status"""
        try:
            order = rh.orders.get_stock_order_info(order_id)
            
            if order:
                return {
                    'order_id': order_id,
                    'state': order.get('state', 'unknown'),
                    'symbol': order.get('symbol', ''),
                    'quantity': float(order.get('quantity', 0)),
                    'price': float(order.get('price', 0)) if order.get('price') else 0.0,
                    'side': order.get('side', ''),
                    'type': order.get('type', '')
                }
            return None
            
        except Exception as e:
            logger.error(f"Error getting order status: {e}")
            return None
    
    def cancel_order(self, order_id: str) -> bool:
        """Cancel an order"""
        try:
            result = rh.orders.cancel_stock_order(order_id)
            if result:
                logger.info(f"Order {order_id} cancelled successfully")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Error cancelling order {order_id}: {e}")
            return False
    
    def get_order_history(self, limit: int = 50) -> List[Dict]:
        """Get order history"""
        try:
            if not self.logged_in:
                return []
            
            orders = rh.orders.get_all_stock_orders()
            
            result = []
            for order in orders[:limit]:
                result.append({
                    'order_id': order.get('id', ''),
                    'symbol': order.get('symbol', ''),
                    'side': order.get('side', ''),
                    'quantity': float(order.get('quantity', 0)),
                    'price': float(order.get('price', 0)) if order.get('price') else 0.0,
                    'state': order.get('state', ''),
                    'created_at': order.get('created_at', ''),
                    'updated_at': order.get('updated_at', '')
                })
            
            return result
            
        except Exception as e:
            logger.error(f"Error getting order history: {e}")
            return []
    
    async def initialize(self):
        """Initialize the broker"""
        logger.info("Initializing Robinhood Broker...")
        
        if self.login():
            account_info = self.get_account_info()
            logger.info(f"Account equity: ${account_info.get('equity', 0):,.2f}")
            logger.info(f"Buying power: ${account_info.get('buying_power', 0):,.2f}")
            logger.info("Robinhood Broker initialized successfully")
        else:
            logger.error("Failed to initialize Robinhood Broker")
    
    async def shutdown(self):
        """Shutdown the broker"""
        logger.info("Shutting down Robinhood Broker...")
        self.logout()
        logger.info("Robinhood Broker shutdown complete")
