#!/usr/bin/env python3
"""
Test script to debug Gemini API connection and model availability
"""

import os
import google.generativeai as genai
from dotenv import load_dotenv

def test_gemini_connection():
    """Test Gemini API connection and available models"""
    
    # Load environment variables
    load_dotenv()
    
    # Check API key
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ GEMINI_API_KEY not found in environment variables")
        return False
    
    print(f"✅ API Key found: {api_key[:10]}...")
    
    # Configure Gemini
    try:
        genai.configure(api_key=api_key)
        print("✅ Gemini API configured successfully")
    except Exception as e:
        print(f"❌ Failed to configure Gemini API: {e}")
        return False
    
    # Test different model names available in free tier
    model_names = [
        'gemini-1.5-flash',      # Fastest multimodal model (free tier)
        'gemini-2.5-flash',      # State-of-the-art multipurpose model (free tier)
        'gemini-2.5-flash-lite', # Smallest and most cost-effective (free tier)
        'gemini-1.5-flash-8b',   # Smallest model for lower intelligence (free tier)
        'gemini-1.5-pro',        # Highest intelligence (free tier)
        'gemini-pro'             # Legacy model name
    ]
    
    working_models = []
    
    for model_name in model_names:
        try:
            print(f"\n🔍 Testing model: {model_name}")
            model = genai.GenerativeModel(model_name)
            
            # Test with a simple prompt
            response = model.generate_content("Hello, this is a test.")
            
            if response and hasattr(response, 'text'):
                print(f"✅ {model_name} works! Response: {response.text[:50]}...")
                working_models.append(model_name)
            else:
                print(f"⚠️  {model_name} responded but no text attribute")
                
        except Exception as e:
            print(f"❌ {model_name} failed: {e}")
    
    print(f"\n📊 Results:")
    print(f"Working models: {working_models}")
    
    if working_models:
        print(f"✅ Found {len(working_models)} working model(s)")
        return True
    else:
        print("❌ No working models found")
        return False

if __name__ == "__main__":
    print("🧪 Testing Gemini API Connection...")
    success = test_gemini_connection()
    
    if success:
        print("\n🎉 Gemini API test completed successfully!")
    else:
        print("\n💥 Gemini API test failed!")
        print("\nTroubleshooting tips:")
        print("1. Check if your API key is valid")
        print("2. Ensure you have access to Gemini API")
        print("3. Check your internet connection")
        print("4. Verify the API key format") 