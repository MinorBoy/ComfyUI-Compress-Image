from .compress_image import CompressImage

NODE_CLASS_MAPPINGS = {
    "compressImage": CompressImage
}

NODE_DISPLAY_NAMES_MAPPINGS = {
    "compressImage": "Compress PNG Image"
}

__all__ = ['NODE_CLASS_MAPPINGS', 'NODE_DISPLAY_NAMES_MAPPINGS']