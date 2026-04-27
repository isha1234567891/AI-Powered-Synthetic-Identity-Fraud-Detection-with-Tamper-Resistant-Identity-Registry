import base64
import os

IMAGE_NAME = "test.jpg"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
image_path = os.path.join(BASE_DIR, IMAGE_NAME)

with open(image_path, "rb") as f:
    
    encoded = base64.b64encode(f.read()).decode().replace("\n", "")

# Save directly to file (NO confusion)
with open("base64.txt", "w") as f:
    f.write(encoded)

print("✅ Base64 saved in base64.txt")
print("📏 Length:", len(encoded))