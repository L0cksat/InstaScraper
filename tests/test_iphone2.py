import instaloader

L = instaloader.Instaloader()
L.context.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
L.load_session_from_file("nickyjdg")

session = L.context._session

# Get posts from iPhone API
resp = session.get(
    "https://i.instagram.com/api/v1/feed/user/25025320/",
    headers={
        "User-Agent": "Instagram 361.0.0.35.82 (iPad13,8; iOS 18_0; en_US; en-US; scale=2.00; 2048x2732; 674117118) AppleWebKit/420+",
    }
)
data = resp.json()
items = data.get("items", [])

# Try to create Post objects from iPhone struct
for item in items[:2]:
    try:
        post = instaloader.Post.from_iphone_struct(L.context, item)
        print("Post shortcode:", post.shortcode)
        print("Post date:", post.date)
        print("Post typename:", post.typename)
        if post.typename == "GraphImage":
            print("Image URL:", post.url[:80])
        print("---")
    except Exception as e:
        print("Failed:", e)
