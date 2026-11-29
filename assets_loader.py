from config import load_image


def load_all_assets():
    assets = {
        "spots": {},
        "molds": {},
        "mold_default": [],
        "overlays": {}
    }

    mold_mapping = {
        "window": "left",
        "window2": "right",
        "sink2": "sink",
        "mirror2": "mirror",
        "tv": "right",
    }

    spot_definitions = {
        "kettle": {"routine": "kettle_routine.png", "anomaly": ["kettle_anomaly_1.png", "kettle_anomaly_2.png"]},
        "lamp": {"routine": "lamp_routine.png", "anomaly": "lamp_anomaly.png"},
        "window": {"routine": "window_routine.png", "anomaly": "window_anomaly.png"},
        "window2": {"routine": "window2_routine.png", "anomaly": "window2_anomaly.png"},
        "sink": {"routine": "sink_routine.png", "anomaly": "sink_anomaly.png"},
        "sink2": {"routine": "sink2_routine.png", "anomaly": "sink2_anomaly.png"},
        "phone": {"routine": "phone_routine.png", "anomaly": "phone_anomaly.png"},
        "wardrobe": {"routine": "wardrobe_routine.png", "anomaly": "wardrobe_anomaly.png"},
        "mirror": {"routine": "mirror_routine.png", "anomaly": "mirror_anomaly.png"},
        "mirror2": {"routine": "mirror_routine.png", "anomaly": "mirror2_anomaly.png"},
        "tv": {"routine": "tv_routine.png", "anomaly": "tv_anomaly.png"},
    }

    for action_type, paths in spot_definitions.items():
        assets["spots"][action_type] = {}
        for state, filename in paths.items():
            if isinstance(filename, list):
                assets["spots"][action_type][state] = [
                    load_image(f"spots/{item}") for item in filename
                ]
            else:
                assets["spots"][action_type][state] = load_image(
                    f"spots/{filename}"
                )

    mold_types = ["default", "lamp", "left", "mirror", "right", "sink", "wardrobe"]
    for mold_type in mold_types:
        assets["molds"][mold_type] = [
            load_image(f"mold/mold_{mold_type}_1.png"),
            load_image(f"mold/mold_{mold_type}_2.png"),
            load_image(f"mold/mold_{mold_type}_3.png"),
        ]

    assets["mold_mapping"] = mold_mapping
    assets["overlays"]["lamp_red"] = load_image("overlays/lamp_overlay_red.png")
    assets["overlays"]["lamp_yellow"] = load_image("overlays/lamp_overlay_yellow.png")
    assets["overlays"]["frame"] = load_image("overlays/frame.png")
    return assets
