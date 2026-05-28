import instaloader

L = instaloader.Instaloader()
L.context.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
L.load_session_from_file("nickyjdg")

session = L.context._session

# Try iPhone API to get user feed
resp = session.get(
    "https://i.instagram.com/api/v1/feed/user/25025320/",
    headers={
        "User-Agent": "Instagram 361.0.0.35.82 (iPad13,8; iOS 18_0; en_US; en-US; scale=2.00; 2048x2732; 674117118) AppleWebKit/420+",
        "X-IG-Device-ID": L.context.iphone_headers.get("x-ig-device-id", ""),
    }
)
print("iPhone API status:", resp.status_code)
if resp.status_code == 200:
    data = resp.json()
    items = data.get("items", [])
    print("Got", len(items), "posts")
    if items:
        print("First post code:", items[0].get("code"))
        print("First post image:", items[0].get("image_versions2", {}).get("candidates", [{}])[0].get("url", "")[:80])
else:
    print("Response:", resp.text[:500])
