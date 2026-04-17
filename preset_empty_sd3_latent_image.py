import comfy.model_management
import torch

from .preset_empty_latent_image import MAX_RESOLUTION, RESOLUTION_PRESETS


class PresetEmptySD3LatentImage:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "resolution": (
                    list(RESOLUTION_PRESETS.keys()),
                    {
                        "default": "1024x1024 (1:1)",
                        "tooltip": "Preset width and height near the same pixel count as 1024x1024.",
                    },
                ),
                "batch_size": (
                    "INT",
                    {
                        "default": 1,
                        "min": 1,
                        "max": 4096,
                        "tooltip": "The number of latent images in the batch.",
                    },
                ),
            }
        }

    RETURN_TYPES = ("LATENT",)
    OUTPUT_TOOLTIPS = ("The empty SD3 latent image batch.",)
    FUNCTION = "generate"
    CATEGORY = "latent/sd3"
    DESCRIPTION = "Create an SD3 empty latent image batch from a preset resolution."
    SEARCH_ALIASES = ["empty", "empty latent", "preset latent", "resolution preset", "blank latent", "sd3"]

    def generate(self, resolution, batch_size=1):
        width, height = RESOLUTION_PRESETS[resolution]
        if width > MAX_RESOLUTION or height > MAX_RESOLUTION:
            raise ValueError(f"Preset resolution exceeds MAX_RESOLUTION: {resolution}")

        latent = torch.zeros(
            [batch_size, 16, height // 8, width // 8],
            device=comfy.model_management.intermediate_device(),
        )
        return ({"samples": latent, "downscale_ratio_spacial": 8},)


NODE_CLASS_MAPPINGS = {
    "PresetEmptySD3LatentImage": PresetEmptySD3LatentImage,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "PresetEmptySD3LatentImage": "Preset Empty SD3 Latent Image",
}
