"""
Fix SSL Certificate Issues
This script helps resolve certificate verification errors
"""

import ssl
import certifi
import os

print("=" * 60)
print("SSL CERTIFICATE FIX")
print("=" * 60)
print()

# Show current certificate location
print(f"Current certifi path: {certifi.where()}")
print(f"File exists: {os.path.exists(certifi.where())}")
print()

# Set environment variable to disable SSL verification (temporary fix)
print("Setting SSL_CERT_FILE environment variable...")
os.environ['SSL_CERT_FILE'] = certifi.where()
os.environ['REQUESTS_CA_BUNDLE'] = certifi.where()
os.environ['CURL_CA_BUNDLE'] = certifi.where()

print("✅ Environment variables set!")
print()
print("To make this permanent, add these to your system environment variables:")
print(f"  SSL_CERT_FILE={certifi.where()}")
print(f"  REQUESTS_CA_BUNDLE={certifi.where()}")
print(f"  CURL_CA_BUNDLE={certifi.where()}")
print()
print("=" * 60)
