import comfy.model_management
import torch

MAX_RESOLUTION = 16384


RESOLUTION_PRESETS = {
    "1024x1024 (1:1)": (1024, 1024),
    "1152x896 (9:7)": (1152, 896),
    "896x1152 (7:9)": (896, 1152),
    "1216x832 (19:13)": (1216, 832),
    "832x1216 (13:19)": (832, 1216),
    "1344x768 (7:4)": (1344, 768),
    "768x1344 (4:7)": (768, 1344),
    "1536x640 (12:5)": (1536, 640),
    "640x1536 (5:12)": (640, 1536),
}


class PresetEmptyLatentImage:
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
    OUTPUT_TOOLTIPS = ("The empty latent image batch.",)
    FUNCTION = "generate"
    CATEGORY = "latent"
    DESCRIPTION = "Create an empty latent image batch from a preset resolution."
    SEARCH_ALIASES = ["empty", "empty latent", "preset latent", "resolution preset", "blank latent"]

    def generate(self, resolution, batch_size=1):
        width, height = RESOLUTION_PRESETS[resolution]
        if width > MAX_RESOLUTION or height > MAX_RESOLUTION:
            raise ValueError(f"Preset resolution exceeds MAX_RESOLUTION: {resolution}")

        latent = torch.zeros(
            [batch_size, 4, height // 8, width // 8],
            device=comfy.model_management.intermediate_device(),
            dtype=comfy.model_management.intermediate_dtype(),
        )
        return ({"samples": latent, "downscale_ratio_spacial": 8},)


NODE_CLASS_MAPPINGS = {
    "PresetEmptyLatentImage": PresetEmptyLatentImage,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "PresetEmptyLatentImage": "Preset Empty Latent Image",
}
