import os
import sys
import instaloader

from instagram_services import process_post
from markdown_service import build_markdown
from storage_service import create_output_dirs
from dotenv import load_dotenv

load_dotenv()



def login(l, login_user, password):
    try:
        l.login(login_user, password)
    except instaloader.TwoFactorAuthRequiredException:
        print("2FA required.")
        if len(sys.argv) > 1:
            code = sys.argv[1]
        else:
            code = input("Enter 2FA code: ").strip()
        l.two_factor_login(code)
    l.save_session_to_file()
    print("Session saved as:", l.test_login())

def get_instaloader():
    login_user = os.getenv("LOGIN_USER")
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
        login(L, login_user, password)
    
    return L


def post_processor(username, post_start, post_end, threshold, base_output_dir):
    try:
        L = get_instaloader()
        session = L.context._session
        search = session.get(f"https://www.instagram.com/web/search/topsearch/?query={username}", headers={"User-Agent": L.context.user_agent})
        if search.status_code  == 200:
            data = search.json()
            users = data.get("users", [])
            if users:
                user = users[0]["user"]
                pk = user["pk"]
                resp = session.get(f"https://i.instagram.com/api/v1/feed/user/{pk}", headers= L.context.iphone_headers)
                items = resp.json()["items"]
            else:
                print("iPhone API request failed.")
                return
        else:
            print(f"General error: {search.status_code}")
            return

        _, images_dir = create_output_dirs(base_output_dir, username)

        posts_data = []

        total_post = post_end

        if total_post > len(items):
            print("Error, post does not exist.")
            return
        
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

    result = post_processor(username, post_start, post_end, threshold, base_output_dir)
    print(result)

if __name__ == "__main__":
    main()
