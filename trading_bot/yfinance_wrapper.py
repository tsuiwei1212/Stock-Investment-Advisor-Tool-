"""
YFinance Wrapper with SSL Fix
Wrapper around yfinance to handle SSL certificate issues
"""

import yfinance as yf
import ssl
import os
import urllib3

# Completely disable SSL verification
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
ssl._create_default_https_context = ssl._create_unverified_context

# Clear all certificate-related environment variables
os.environ.pop('SSL_CERT_FILE', None)
os.environ.pop('REQUESTS_CA_BUNDLE', None)
os.environ.pop('CURL_CA_BUNDLE', None)
os.environ['PYTHONHTTPSVERIFY'] = '0'

# Monkey patch requests to disable SSL verification
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.ssl_ import create_urllib3_context

class NoSSLAdapter(HTTPAdapter):
    def init_poolmanager(self, *args, **kwargs):
        context = create_urllib3_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        kwargs['ssl_context'] = context
        return super().init_poolmanager(*args, **kwargs)

# Apply the adapter to requests session
session = requests.Session()
session.mount('https://', NoSSLAdapter())
session.verify = False

# Patch yfinance to use our session
yf.utils.get_json = lambda url, proxy=None, session=session: session.get(url).json()

def Ticker(symbol):
    """Wrapper for yf.Ticker with SSL disabled"""
    ticker = yf.Ticker(symbol)
    if hasattr(ticker, 'session'):
        ticker.session.verify = False
        ticker.session.mount('https://', NoSSLAdapter())
    return ticker

def download(*args, **kwargs):
    """Wrapper for yf.download with SSL disabled"""
    kwargs['verify'] = False
    return yf.download(*args, **kwargs)
