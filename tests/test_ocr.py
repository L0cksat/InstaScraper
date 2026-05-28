from ocr_service import extract_text_from_image

image_path = "test_images/ocr_test.jpg"

text = extract_text_from_image(image_path)

print("Texto detectado:")
print(text)