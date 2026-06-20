"""Quick API test script."""

import asyncio
import httpx

BASE_URL = "http://localhost:8000/api/v1"


async def test_health():
    """Test health endpoint."""
    async with httpx.AsyncClient() as client:
        response = await client.get("http://localhost:8000/health")
        print(f"✅ Health Check: {response.status_code}")
        print(f"   Response: {response.json()}\n")


async def test_register():
    """Test user registration."""
    async with httpx.AsyncClient() as client:
        data = {
            "email": "demo@linguaai.com",
            "password": "Demo@2026!",
            "full_name": "Demo User"
        }
        response = await client.post(f"{BASE_URL}/auth/register", json=data)
        print(f"✅ Register: {response.status_code}")
        if response.status_code == 201:
            print(f"   User created: {response.json()['email']}\n")
        else:
            print(f"   Response: {response.json()}\n")


async def test_login():
    """Test login and return token."""
    async with httpx.AsyncClient() as client:
        data = {
            "username": "demo@linguaai.com",
            "password": "Demo@2026!"
        }
        response = await client.post(
            f"{BASE_URL}/auth/login/access-token",
            data=data
        )
        print(f"✅ Login: {response.status_code}")
        if response.status_code == 200:
            token = response.json()["access_token"]
            print(f"   Token obtained (first 20 chars): {token[:20]}...\n")
            return token
        else:
            print(f"   Response: {response.json()}\n")
            return None


async def test_translation(token):
    """Test translation endpoint."""
    if not token:
        print("⚠️  Skipping translation test (no token)\n")
        return

    async with httpx.AsyncClient() as client:
        headers = {"Authorization": f"Bearer {token}"}
        data = {
            "text": "Hello, how are you today?",
            "target_language": "es",
            "include_analysis": True
        }
        response = await client.post(
            f"{BASE_URL}/translate/",
            json=data,
            headers=headers
        )
        print(f"✅ Translation: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"   Original: {result['original_text']}")
            print(f"   Translated: {result['translated_text']}")
            print(f"   Tone: {result.get('tone', 'N/A')}\n")
        else:
            print(f"   Response: {response.json()}\n")


async def test_languages():
    """Test supported languages endpoint."""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/translate/languages")
        print(f"✅ Languages: {response.status_code}")
        if response.status_code == 200:
            languages = response.json()
            print(f"   Supported languages: {len(languages)}")
            print(f"   Examples: {', '.join([l['name'] for l in languages[:5]])}\n")


async def main():
    """Run all tests."""
    print("🚀 Testing LinguaAI API\n")
    print("=" * 60)
    
    await test_health()
    await test_languages()
    await test_register()
    token = await test_login()
    await test_translation(token)
    
    print("=" * 60)
    print("✅ All tests completed!\n")


if __name__ == "__main__":
    asyncio.run(main())
