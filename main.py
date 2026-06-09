import os
import sys
import instaloader

from instagram_services import process_post
from markdown_service import build_markdown
from storage_service import create_output_dirs
from dotenv import load_dotenv

load_dotenv()


'''
Attempt to log in with the given credentials.
If 2FA is required, uses the provided code (or prompts for one) to complete login.
Saves the session file on success.
'''

def login(l, login_user, password, code=None):
    try:
        l.login(login_user, password)
    except instaloader.TwoFactorAuthRequiredException:
        if code is None:
            print("2FA required.")
            if len(sys.argv) > 1:
                code = sys.argv[1]
            else:
                code = input("Enter 2FA code: ").strip()
        l.two_factor_login(code)
    l.save_session_to_file()
    print("Session saved as:", l.test_login())

'''
Set up and return an Instaloader instance with auth context.
Falls back to .env for missing credentials. Tries to load a saved session first,
and if none exists, logs in via login() and saves the session.
'''

def get_instaloader(login_user=None, password=None, code=None):
    if login_user is None:
        login_user = os.getenv("LOGIN_USER")
    if password is None:
        password = os.getenv("LOGIN_PASSWORD")
    L = instaloader.Instaloader()
    L.context.user_agent = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
    )

    logged_in = False

    try:
        L.load_session_from_file(login_user)
        if L.test_login() is not None:
            print("Session loaded as:", L.test_login())
            logged_in = True
    except FileNotFoundError:
        print("No saved session, logging in...")

    if not logged_in:
        login(L, login_user, password, code)
    
    return L

'''
Core orchestrator: finds the target user's PK via Instagram's web search API,
then fetches their feed using the iPhone API (workaround for instaloader's broken
doc_id queries). Paginates until the requested post range is covered. Processes
each post through process_post(), then builds and returns the final markdown via build_markdown().
'''

def post_processor(username, post_start, post_end, threshold, base_output_dir, login_user=None, login_password=None, code=None):
    try:
        L = get_instaloader(login_user, login_password, code)
        session = L.context._session
        search = session.get(f"https://www.instagram.com/web/search/topsearch/?query={username}", headers={"User-Agent": L.context.user_agent})
        if search.status_code  == 200:
            data = search.json()
            users = data.get("users", [])
            if users:
                user = users[0]["user"]
                pk = user["pk"]
                resp = session.get(f"https://i.instagram.com/api/v1/feed/user/{pk}", headers= L.context.iphone_headers)
                data = resp.json()
                items = data["items"]
                while data.get("more_available") and len(items) < post_end:
                    max_id = data["next_max_id"]
                    resp = session.get(f"https://i.instagram.com/api/v1/feed/user/{pk}?max_id={max_id}", headers=L.context.iphone_headers)
                    data = resp.json()
                    items.extend(data["items"])
            else:
                raise ValueError("No users found for this account.")
        else:
            raise ValueError(f"Search API returned status {search.status_code}")

        _, images_dir = create_output_dirs(base_output_dir, username)

        posts_data = []

        total_post = post_end

        if total_post > len(items):
            raise ValueError(f"Post {post_end} does not exist. Only {len(items)} posts available.")
        
        for i in range(post_start, post_end + 1):
            target_item = items[i -1]
            post = instaloader.Post.from_iphone_struct(L.context, target_item)
            try:
                post_data = process_post(post, images_dir)
                if post_data["images"]:
                    posts_data.append(post_data)
            except Exception as e:
                print(f"An error ocurred processing the post, {e}")

        markdown_content = build_markdown(username, posts_data, threshold)
        
        return markdown_content
    except Exception as e:
        print(f"General Error: {e}")
        raise

'''
CLI entry point. Prompts the user for a target username and post range,
loads the OCR threshold from .env, then calls post_processor() and prints
the resulting markdown.
'''

def main():
    username = input("Please enter username to search:").strip()
    threshold = float(os.getenv("OCR_THRESHOLD", "0.6"))
    try:
        post_start = int(input("Enter the post number from which you want to start: "))
    except ValueError:
        print("Please enter a valid number.")
        return
    try:
        post_end = int(input("Please enter the post number to which want to end: "))
    except ValueError:
        print("Please enter a valid number.")
        return
    base_output_dir = "results"

    try:
        result = post_processor(username, post_start, post_end, threshold, base_output_dir)
        print(result)
    except ValueError as e:
        print(f"Error: {e}")

'''
Run main() only when executed directly (not when imported).
'''
if __name__ == "__main__":
    main()
