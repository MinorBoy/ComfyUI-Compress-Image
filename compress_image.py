import subprocess
import os
import tempfile
import torch
from PIL import Image
from io import BytesIO
import numpy as np

class CompressImage:
    """
    A node for compressing PNG images using pngquant.
    """

    RETURN_TYPES = ("IMAGE",)
    FUNCTION = "compress"
    CATEGORY = "Image Processing"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
                "quality": ("INT", {
                    "default": 80,
                    "min": 0,
                    "max": 100,
                    "step": 1,
                    "display": "Quality (0-100)"
                }),
            },
        }

    def __init__(self):
        self.output_image = None

    def compress(self, image, quality):
        """
        Compress the input image using pngquant.
        """
        if image is None:
            raise ValueError("No image loaded.")

        # Print the shape of the input tensor for debugging
        print(f"Input tensor shape: {image.shape}")

        # Convert tensor image to PIL Image
        img = self.tensor2pil(image)

        # Save PIL Image to BytesIO
        img_bytes = self.pil_to_bytes(img)

        # Write BytesIO to temporary file
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
            tmp_file.write(img_bytes)
            input_path = tmp_file.name

        output_path = input_path.replace('.png', '_compressed.png')

        # print(input_path)
        # print(output_path)
        # print(quality)

        # Run pngquant command using the relative path
        pngquant_path = os.path.join(os.path.dirname(__file__), 'pngquant', 'pngquant.exe')
        print(pngquant_path)

        try:
            # Run pngquant and capture output
            result = subprocess.run(
                [pngquant_path, f'--quality={quality}', input_path, '--output', output_path],
                check=True,  # Raise an exception for non-zero exit codes
                stdout=subprocess.PIPE,  # Capture standard output
                stderr=subprocess.PIPE   # Capture standard error
            )
            print("pngquant output:", result.stdout.decode())  # Print standard output
        except subprocess.CalledProcessError as e:
            print("Return code:", e.returncode)
            if e.returncode == 99 :
                print("Auto fix quality ...")
                # Adjust quality setting to use a range
                quality = f'{quality}' if quality < 90 else '65-89'  # Use a range if quality >= 90
                # Run pngquant and capture output
                result = subprocess.run(
                    [pngquant_path, f'--quality={quality}', input_path, '--output', output_path],
                    check=True,  # Raise an exception for non-zero exit codes
                    stdout=subprocess.PIPE,  # Capture standard output
                    stderr=subprocess.PIPE   # Capture standard error
                )
                print("pngquant output:", result.stdout.decode())  # Print standard output
            else:
                print("Error occurred while running pngquant:")
                print("Return code:", e.returncode)
                print("Standard output:", e.stdout.decode())
                print("Standard error:", e.stderr.decode())
                os.remove(input_path)
                raise  # Re-raise the exception after logging


        # Load the compressed image using PIL
        compressed_img = Image.open(output_path)

        # Convert PIL Image back to tensor
        compressed_tensor = self.pil2tensor(compressed_img.convert("RGB"))

        os.remove(input_path)
        os.remove(output_path)
        return (compressed_tensor,)

    # Tensor to PIL (grabbed from WAS Suite)
    def tensor2pil(self, image: torch.Tensor) -> Image.Image:
        return Image.fromarray(np.clip(255. * image.cpu().numpy().squeeze(), 0, 255).astype(np.uint8))

    # Convert PIL to Tensor (grabbed from WAS Suite)
    def pil2tensor(self, image: Image.Image) -> torch.Tensor:
        return torch.from_numpy(np.array(image).astype(np.float32) / 255.0).unsqueeze(0)


    def pil_to_bytes(self, pil_image):
        """
        Convert a PIL Image to bytes.
        """
        img_bytes = BytesIO()
        pil_image.save(img_bytes, format='PNG')
        return img_bytes.getvalue()



# Register the node with ComfyUI
NODE_CLASS_MAPPINGS = {
    "CompressImage": CompressImage
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "CompressImage": "Compress PNG Image"
}