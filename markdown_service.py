from pathlib import Path


'''
Build the final markdown string from the extracted post data.
Iterates over posts and their images — if OCR text is garbled (is_text_scrambled),
embeds the image directly; otherwise displays the cleaned OCR text.

'''
def build_markdown(username, posts_data, threshold):
    lines = [f"# Profile: {username}", ""]

    for post_index, post in enumerate(posts_data, start=1):
        lines.append(f"## Post {post_index}")
        lines.append(f"- Date: {post['date']}")
        lines.append(f"- URL: {post['url']}")
        lines.append(f"- Total number of images: {len(post['images'])}")
        lines.append("")
        lines.append("### Caption")
        lines.append(post["caption"] or "No caption")
        lines.append("")

        if not post["images"]:
            lines.append("### Images")
            lines.append("No processed images have been found")
            lines.append("")
        else:
            for image_index, image_data in enumerate(post["images"], start=1):
                lines.append(f"### Images {image_index}")
                lines.append(f"- Route: {image_data['image_path']}")
                lines.append("")
                if is_text_scrambled(image_data["ocr_text"], threshold):
                    filename = Path(image_data["image_path"]).name
                    lines.append(f"![Image {image_index}](../images/{filename})")
                    lines.append("")
                else:
                    lines.append("#### Text detected")
                    lines.append(image_data["ocr_text"] or "No text has been detected.")
                    lines.append("")

        combined_text = "\n\n".join(
            image["ocr_text"]
            for image in post["images"]
            if image["ocr_text"].strip()
        )

        lines.append("### Complete post text")
        lines.append(combined_text or "No text was detected in any image.")
        lines.append("")
        lines.append("---")
        lines.append("")

    return "\n".join(lines)

def is_text_scrambled(combined_text, threshold):
    text_stripped = combined_text.strip()
    letter_count = sum(1 for char in text_stripped if char.isalpha())
    total_length = len(text_stripped)
    if not text_stripped:
        return True
    ratio = letter_count / total_length
    if ratio > threshold:
        return False
    elif ratio == 0:
        return True
    else:
        return True
   
