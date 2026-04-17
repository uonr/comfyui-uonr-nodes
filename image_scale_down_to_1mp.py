import math

import comfy.utils

MAX_TOTAL_PIXELS = 1024 * 1024


class ImageScaleDownTo1MP:
    upscale_methods = ["nearest-exact", "bilinear", "area", "bicubic", "lanczos"]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
                "upscale_method": (cls.upscale_methods, {"default": "lanczos"}),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    OUTPUT_TOOLTIPS = ("The original image when it is at or below 1024x1024 pixels, otherwise a downscaled image.",)
    FUNCTION = "scale_down"
    CATEGORY = "image/upscaling"
    DESCRIPTION = "Scale an image down to at most 1024x1024 total pixels while preserving aspect ratio."
    SEARCH_ALIASES = ["downscale", "resize", "resize image", "scale image", "max pixels", "1mp"]

    def scale_down(self, image, upscale_method):
        height = image.shape[1]
        width = image.shape[2]
        total_pixels = width * height

        if total_pixels <= MAX_TOTAL_PIXELS:
            return (image,)

        scale_by = math.sqrt(MAX_TOTAL_PIXELS / total_pixels)
        target_width = max(1, round(width * scale_by))
        target_height = max(1, round(height * scale_by))

        while target_width * target_height > MAX_TOTAL_PIXELS:
            if target_width >= target_height:
                target_width -= 1
            else:
                target_height -= 1

        samples = image.movedim(-1, 1)
        scaled = comfy.utils.common_upscale(samples, target_width, target_height, upscale_method, "disabled")
        return (scaled.movedim(1, -1),)


NODE_CLASS_MAPPINGS = {
    "ImageScaleDownTo1MP": ImageScaleDownTo1MP,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ImageScaleDownTo1MP": "Image Scale Down To 1MP",
}
