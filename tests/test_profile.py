import instaloader

L = instaloader.Instaloader()
L.context.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
L.load_session_from_file("nickyjdg")

# Get own profile using the working graphql_query
profile = instaloader.Profile.own_profile(L.context)
print("Own profile ID:", profile.userid)
print("Own username:", profile.username)

# Now try to use from_id with this known ID
try:
    profile2 = instaloader.Profile.from_id(L.context, profile.userid)
    print("from_id result username:", profile2.username)
    print("from_id works!")
except Exception as e:
    print("from_id failed:", e)
