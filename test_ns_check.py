#!/usr/bin/env python3
"""
Test script for NS checking functionality
This script tests the updated Aws.py and GoDaddy.py classes
"""

import json
from Aws import Aws
from GoDaddy import GoDaddy

def test_godaddy():
    """Test GoDaddy API integration"""
    print("\n" + "="*60)
    print("Testing GoDaddy API Integration")
    print("="*60)
    
    # Test with sample data
    try:
        # This will fail without real credentials, but tests the structure
        godaddy = GoDaddy("test_key:test_secret")
        print("✓ GoDaddy client initialized successfully")
        print(f"  API URL: {godaddy.godaddy_api_url}")
        print(f"  Headers configured: {bool(godaddy.headers)}")
    except Exception as e:
        print(f"✗ GoDaddy initialization error: {e}")

def test_aws():
    """Test AWS API integration"""
    print("\n" + "="*60)
    print("Testing AWS API Integration")
    print("="*60)
    
    try:
        # This will fail without real credentials, but tests the structure
        aws = Aws("test_access_key", "test_secret_key")
        print("✓ AWS client initialized successfully")
        print(f"  Client type: {type(aws.client).__name__}")
    except Exception as e:
        print(f"✗ AWS initialization error: {e}")

def test_nameserver_comparison():
    """Test nameserver comparison logic"""
    print("\n" + "="*60)
    print("Testing Nameserver Comparison Logic")
    print("="*60)
    
    # Sample nameservers from the JSON files
    godaddy_ns = [
        "ns-1641.awsdns-13.co.uk",
        "ns-455.awsdns-56.com",
        "ns-563.awsdns-06.net",
        "ns-1178.awsdns-19.org"
    ]
    
    aws_ns = [
        "ns-495.awsdns-61.com",
        "ns-1055.awsdns-03.org",
        "ns-723.awsdns-26.net",
        "ns-1718.awsdns-22.co.uk"
    ]
    
    # Normalize for comparison
    godaddy_set = set([ns.lower().rstrip('.') for ns in godaddy_ns])
    aws_set = set([ns.lower().rstrip('.') for ns in aws_ns])
    
    is_compliant = godaddy_set == aws_set
    
    print(f"GoDaddy NS: {sorted(godaddy_set)}")
    print(f"AWS NS: {sorted(aws_set)}")
    print(f"Compliant: {is_compliant}")
    print(f"Status: {'✓ Match' if is_compliant else '✗ Mismatch'}")
    
    # Test with matching nameservers
    print("\nTesting with matching nameservers:")
    godaddy_set2 = set(["ns-1.example.com", "ns-2.example.com"])
    aws_set2 = set(["ns-1.example.com", "ns-2.example.com"])
    is_compliant2 = godaddy_set2 == aws_set2
    print(f"Status: {'✓ Match' if is_compliant2 else '✗ Mismatch'}")

def load_sample_responses():
    """Load and display sample JSON responses"""
    print("\n" + "="*60)
    print("Sample JSON Responses")
    print("="*60)
    
    try:
        with open('json_response/godaddy_domains.json', 'r') as f:
            godaddy_data = json.load(f)
            print(f"\n✓ GoDaddy Sample Domain: {godaddy_data.get('domain')}")
            print(f"  Nameservers: {godaddy_data.get('nameServers', [])}")
    except Exception as e:
        print(f"✗ Error loading GoDaddy sample: {e}")
    
    try:
        with open('json_response/zone_info.json', 'r') as f:
            aws_data = json.load(f)
            zone_name = aws_data.get('HostedZone', {}).get('Name', 'N/A')
            nameservers = aws_data.get('DelegationSet', {}).get('NameServers', [])
            print(f"\n✓ AWS Sample Zone: {zone_name}")
            print(f"  Nameservers: {nameservers}")
    except Exception as e:
        print(f"✗ Error loading AWS sample: {e}")

if __name__ == "__main__":
    print("\n🧪 NS Check Test Suite")
    print("="*60)
    
    test_godaddy()
    test_aws()
    test_nameserver_comparison()
    load_sample_responses()
    
    print("\n" + "="*60)
    print("✓ Test suite completed")
    print("="*60 + "\n")

