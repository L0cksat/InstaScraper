


def build_markdown(username, posts_data):
    lines = [f"# Perfil: {username}", ""]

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
                lines.append(f"- Ruta: {image_data['image_path']}")
                lines.append("")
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


   
