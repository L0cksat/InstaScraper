import instaloader, requests, json

L = instaloader.Instaloader()
L.context.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
L.load_session_from_file("nickyjdg")

session = L.context._session

# Try the search API
resp = session.get(
    "https://www.instagram.com/web/search/topsearch/?query=instagram",
    headers={"User-Agent": L.context.user_agent}
)
print("Search API status:", resp.status_code)
if resp.status_code == 200:
    data = resp.json()
    users = data.get("users", [])
    if users:
        user = users[0]["user"]
        print("Found user - pk:", user.get("pk"), "username:", user.get("username"))
    else:
        print("No users found")
else:
    print("Response:", resp.text[:500])
