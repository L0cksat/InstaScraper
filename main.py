import os
import sys
import instaloader

from instagram_services import process_post
from markdown_service import build_markdown
from storage_service import save_markdown, create_output_dirs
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


def main():
    username = input("Please enter username to search:").strip()
    login_user = os.getenv("LOGIN_USER")
    password = os.getenv("LOGIN_PASSWORD")
    threshold = float(os.getenv("OCR_THRESHOLD", "0.6"))
    try:
        post_number = int(input("Enter the post number you want to obtain: "))
    except ValueError:
        print("Please enter a valid number.")
        return
    base_output_dir = "results"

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

    try:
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

        profile_dir, images_dir = create_output_dirs(base_output_dir, username)

        posts_data = []

        if post_number > len(items):
            print("Error, post does not exist.")
            return
        target_item = items[post_number -1]
        post = instaloader.Post.from_iphone_struct(L.context, target_item)
        try:
            post_data = process_post(post, images_dir)
            if post_data["images"]:
                posts_data.append(post_data)
        except Exception as e:
            print(f"An error ocurred processing the post, {e}")

        markdown_content = build_markdown(username, posts_data, threshold)
        markdown_path = profile_dir / f"{username}_post_{post_number}.md"
        save_markdown(markdown_content, markdown_path)
        print(f"Markdown saved: {markdown_path}")
    except Exception as e:
        print(f"General Error: {e}")

if __name__ == "__main__":
    main()
