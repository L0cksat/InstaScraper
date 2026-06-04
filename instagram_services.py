import requests
from ocr_service import extract_text_from_image
from pathlib import Path


def download_image(image_url, destination_path):
    destination_path= Path(destination_path)
    destination_path.parent.mkdir(parents=True, exist_ok=True)

    response = requests.get(image_url, timeout=20)
    response.raise_for_status()

    with open(destination_path, "wb") as f:
        f.write(response.content)
    return destination_path

'''
process_post():
Process an Instagram post into structured data.
Handles GraphImage (single image) and GraphSidecar (slideshow) — downloads each image,
runs OCR on it, and returns a dict with date, url, caption, and image data.
'''
def process_post(post, images_dir):
    images_dir = Path(images_dir)
    post_data = {
        "date": str(post.date.date()),
        "url": f"https://www.instagram.com/p/{post.shortcode}",
        "caption": post.caption or "",
        "images": []
    }

    if post.typename == "GraphImage":
        image_url = post.url
        filename = f"{post.shortcode}_1.jpg"
        image_path = images_dir / filename

        download_image(image_url, image_path)
        ocr_text = extract_text_from_image(image_path)

        post_data["images"].append({
            "image_path": str(image_path),
            "ocr_text": ocr_text
            })

    elif post.typename == "GraphSidecar":
        for index, node in enumerate(post.get_sidecar_nodes(), start=1):
            if node.is_video:
                continue
            image_url = node.display_url
            filename = f"{post.shortcode}_{index}"
            image_path = images_dir / filename

            download_image(image_url, image_path)
            ocr_text = extract_text_from_image(image_path)

            post_data["images"].append({
                "image_path": str(image_path),
                "ocr_text": ocr_text
            })
    return post_data






