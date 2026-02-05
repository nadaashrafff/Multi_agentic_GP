#!/bin/bash
# Quick setup script for Gemini API key

echo "============================================"
echo "🔑 Gemini API Key Setup"
echo "============================================"
echo ""

# Check if .env exists
if [ -f ".env" ]; then
    echo "✅ Found existing .env file"
else
    echo "📝 Creating .env from template..."
    cp .env.example .env
    echo "✅ Created .env file"
fi

echo ""
echo "📋 Next Steps:"
echo ""
echo "1. Get your FREE Gemini API key:"
echo "   → Visit: https://aistudio.google.com/apikey"
echo "   → Sign in with Google account"
echo "   → Click 'Get API Key' → 'Create API Key'"
echo "   → Copy the key (starts with AIzaSy...)"
echo ""
echo "2. Add the key to your .env file:"
echo "   → Open: nano .env"
echo "   → Find: GOOGLE_API_KEY=your_google_api_key_here"
echo "   → Replace with: GOOGLE_API_KEY=AIzaSy...your-actual-key"
echo "   → Save: Ctrl+O, Enter, Ctrl+X"
echo ""
echo "3. Test the integration:"
echo "   → Run: python tests/test_gemini_integration.py"
echo ""
echo "============================================"
echo "💡 Tip: Free tier gives you 1,500 requests/day!"
echo "============================================"
