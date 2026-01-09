import sys
sys.path.insert(0, "c:/projects/glm-api/src/semantix-sdk")
from Gemini import Client
import asyncio
import base64
from pathlib import Path


async def test_image_generation():
    """Test Gemini image generation."""
    client = Client(model="gemini-2.5-flash-image")

    print("=" * 50)
    print("Test 1: Basic image generation with aspect_ratio")
    print("=" * 50)

    try:
        result = await client.image.create(
            prompt="A cute orange cat wearing a tiny blue hat, digital art style",
            aspect_ratio="1:1"
        )

        print(f"Result keys: {result.keys()}")
        print(f"Number of images: {len(result['data'])}")
        print(f"MIME type: {result['data'][0]['mime_type']}")
        print(f"Base64 length: {len(result['data'][0]['b64_json'])} chars")

        # Save image
        img_data = base64.b64decode(result['data'][0]['b64_json'])
        output_path = Path("test_output_1.png")
        output_path.write_bytes(img_data)
        print(f"Saved to: {output_path.absolute()}")

    except Exception as e:
        print(f"Error: {e}")

    print()
    print("=" * 50)
    print("Test 2: Image generation with size parameter")
    print("=" * 50)

    try:
        result = await client.image.create(
            prompt="A serene mountain landscape at sunset with a lake reflection",
            size="1344x768"  # Should map to 16:9
        )

        print(f"Result keys: {result.keys()}")
        print(f"Number of images: {len(result['data'])}")
        print(f"MIME type: {result['data'][0]['mime_type']}")
        print(f"Base64 length: {len(result['data'][0]['b64_json'])} chars")

        # Save image
        img_data = base64.b64decode(result['data'][0]['b64_json'])
        output_path = Path("test_output_2.png")
        output_path.write_bytes(img_data)
        print(f"Saved to: {output_path.absolute()}")

    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    asyncio.run(test_image_generation())
