import subprocess
import os

class CompressImage:
    def __init__(self):
        self.input_image = None
        self.output_image = None

    def load_image(self, image_path):
        self.input_image = image_path

    def compress(self):
        if not self.input_image:
            raise ValueError("No image loaded.")
        
        output_path = self.input_image.replace('.png', '_compressed.png')
        subprocess.run(['pngquant', '--quality=65-80', self.input_image, '--output', output_path])
        self.output_image = output_path

    def preview_image(self):
        if not self.output_image:
            raise ValueError("No compressed image available.")
        return self.output_image

    def save_image(self, save_path):
        if not self.output_image:
            raise ValueError("No compressed image to save.")
        os.rename(self.output_image, save_path)