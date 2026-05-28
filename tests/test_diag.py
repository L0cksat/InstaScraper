import instaloader, os

L = instaloader.Instaloader()
L.context.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"

L.load_session_from_file("nickyjdg")
print("Logged in as:", L.context.test_login())

profile = instaloader.Profile.from_id(L.context, 25025320)
print("from_id OK:", profile.username)

posts = list(profile.get_posts())
print("get_posts OK:", len(posts), "posts")
if posts:
    print("First post shortcode:", posts[0].shortcode)
