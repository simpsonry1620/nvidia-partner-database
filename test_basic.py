#!/usr/bin/env python3
"""
Basic test script to verify the NVIDIA Partner Database Server setup.
Run this after setting up the database and starting the server.
"""

import requests
import json
from datetime import datetime


def test_health_check():
    """Test the health check endpoint"""
    try:
        response = requests.get("http://localhost:8000/health")
        print(f"Health check: {response.status_code}")
        if response.status_code == 200:
            print("✅ Health check passed")
            return True
        else:
            print("❌ Health check failed")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to server. Make sure it's running on localhost:8000")
        return False


def test_create_partner():
    """Test creating a partner"""
    partner_data = {
        "name": "John Smith",
        "company_name": "AI Solutions Inc",
        "email": "john.smith@aisolutions.com",
        "phone": "+1-555-0123",
        "website": "https://aisolutions.com",
        "address": "123 AI Street",
        "city": "San Francisco",
        "state": "CA",
        "country": "USA",
        "postal_code": "94105",
        "partner_type": "VAR",
        "partner_tier": "Gold",
        "partner_since": datetime.now().isoformat(),
        "certifications": ["NVIDIA AI Specialist", "CUDA Certified"],
        "specializations": ["AI/ML", "Computer Vision", "Deep Learning"],
        "annual_revenue": 5000000.0,
        "employee_count": 50,
        "primary_industries": ["Technology", "Healthcare", "Finance"]
    }
    
    try:
        response = requests.post(
            "http://localhost:8000/api/v1/partners/",
            json=partner_data,
            headers={"Content-Type": "application/json"}
        )
        print(f"Create partner: {response.status_code}")
        if response.status_code == 200:
            print("✅ Partner created successfully")
            return response.json()
        else:
            print(f"❌ Failed to create partner: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Error creating partner: {e}")
        return None


def test_create_customer():
    """Test creating a customer"""
    customer_data = {
        "name": "Jane Doe",
        "company_name": "TechCorp",
        "email": "jane.doe@techcorp.com",
        "phone": "+1-555-0456",
        "website": "https://techcorp.com",
        "address": "456 Tech Avenue",
        "city": "Austin",
        "state": "TX",
        "country": "USA",
        "postal_code": "73301",
        "customer_type": "Enterprise",
        "industry": "Technology",
        "use_cases": ["AI Training", "Inference", "Data Analytics"],
        "technologies": ["TensorFlow", "PyTorch", "CUDA"],
        "annual_revenue": 10000000.0,
        "employee_count": 200,
        "company_size": "200+",
        "nvidia_products": ["A100", "V100", "RTX 4090"],
        "partner_referral": "AI Solutions Inc",
        "customer_since": datetime.now().isoformat()
    }
    
    try:
        response = requests.post(
            "http://localhost:8000/api/v1/customers/",
            json=customer_data,
            headers={"Content-Type": "application/json"}
        )
        print(f"Create customer: {response.status_code}")
        if response.status_code == 200:
            print("✅ Customer created successfully")
            return response.json()
        else:
            print(f"❌ Failed to create customer: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Error creating customer: {e}")
        return None


def test_get_partners():
    """Test getting partners list"""
    try:
        response = requests.get("http://localhost:8000/api/v1/partners/")
        print(f"Get partners: {response.status_code}")
        if response.status_code == 200:
            partners = response.json()
            print(f"✅ Retrieved {len(partners)} partners")
            return partners
        else:
            print(f"❌ Failed to get partners: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Error getting partners: {e}")
        return None


def test_get_customers():
    """Test getting customers list"""
    try:
        response = requests.get("http://localhost:8000/api/v1/customers/")
        print(f"Get customers: {response.status_code}")
        if response.status_code == 200:
            customers = response.json()
            print(f"✅ Retrieved {len(customers)} customers")
            return customers
        else:
            print(f"❌ Failed to get customers: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Error getting customers: {e}")
        return None


def test_vector_search():
    """Test vector search functionality"""
    search_data = {
        "query": "AI and machine learning specialists",
        "limit": 5,
        "similarity_threshold": 0.7
    }
    
    try:
        # Test partner vector search
        response = requests.post(
            "http://localhost:8000/api/v1/partners/search/vector",
            json=search_data,
            headers={"Content-Type": "application/json"}
        )
        print(f"Partner vector search: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Partner search found {result['total_found']} results")
        else:
            print(f"❌ Partner search failed: {response.text}")
        
        # Test customer vector search
        response = requests.post(
            "http://localhost:8000/api/v1/customers/search/vector",
            json=search_data,
            headers={"Content-Type": "application/json"}
        )
        print(f"Customer vector search: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Customer search found {result['total_found']} results")
        else:
            print(f"❌ Customer search failed: {response.text}")
            
    except Exception as e:
        print(f"❌ Error in vector search: {e}")


def test_statistics():
    """Test statistics endpoints"""
    try:
        # Test partner statistics
        response = requests.get("http://localhost:8000/api/v1/partners/stats/summary")
        print(f"Partner stats: {response.status_code}")
        if response.status_code == 200:
            stats = response.json()
            print(f"✅ Partner stats: {stats['total_partners']} total partners")
        else:
            print(f"❌ Partner stats failed: {response.text}")
        
        # Test customer statistics
        response = requests.get("http://localhost:8000/api/v1/customers/stats/summary")
        print(f"Customer stats: {response.status_code}")
        if response.status_code == 200:
            stats = response.json()
            print(f"✅ Customer stats: {stats['total_customers']} total customers")
        else:
            print(f"❌ Customer stats failed: {response.text}")
            
    except Exception as e:
        print(f"❌ Error in statistics: {e}")


def main():
    """Run all tests"""
    print("🧪 Testing NVIDIA Partner Database Server")
    print("=" * 50)
    
    # Test health check
    if not test_health_check():
        print("\n❌ Server is not running. Please start the server first.")
        return
    
    print("\n" + "=" * 50)
    
    # Test creating data
    partner = test_create_partner()
    customer = test_create_customer()
    
    print("\n" + "=" * 50)
    
    # Test retrieving data
    partners = test_get_partners()
    customers = test_get_customers()
    
    print("\n" + "=" * 50)
    
    # Test vector search
    test_vector_search()
    
    print("\n" + "=" * 50)
    
    # Test statistics
    test_statistics()
    
    print("\n" + "=" * 50)
    print("✅ Basic testing completed!")


if __name__ == "__main__":
    main()
