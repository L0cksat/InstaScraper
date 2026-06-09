from pathlib import Path

'''
Create the parent directory if needed, write the content to a markdown file,
and return the output path.
'''

def save_markdown(content, output_path):
    try:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)

        return output_path
    except Exception as e:
        print(f"An error ocurred while saving the markdown in {output_path}: {e}")

def create_output_dirs(base_dir, username):
    username = username.lstrip("@")
    base_dir = Path(base_dir)
    profile_dir = base_dir / username
    images_dir = base_dir / "images"

    images_dir.mkdir(parents=True, exist_ok=True)

    return profile_dir, images_dir