from io import BytesIO
from PIL import Image, ImageOps
import streamlit as st

from app.components import (
    disclaimer,
    empty_state,
    notice,
    page_header,
    source_badge,
    stepper,
    temp_badge,
)
from src.services import nutrition_service, recognition_service


def render() -> None:
    page_header("Scan food", "Upload or photograph one Indian dish.")
    if recognition_service.is_model_available():
        notice("info", "Food classification is connected; the recognition workflow is not part of Stage 1.")
    else:
        notice("info", "Manual food selection — AI model not connected")
    temp_badge("No prediction values are generated in this UI")
    stepper(["Photo", "Confirm", "Portion"], 0)

    uploaded = st.file_uploader("Dish photo", type=["jpg", "jpeg", "png"])
    camera = st.camera_input("Use camera")
    image = camera or uploaded

    if uploaded and not (uploaded.name.lower().endswith((".jpg", ".jpeg", ".png"))):
        st.error("Unsupported file type.")

    if image:
        try:
            pil_image = Image.open(BytesIO(image.getvalue()))
            pil_image = ImageOps.exif_transpose(pil_image)
            pil_image.convert("RGB")
            st.image(pil_image, caption="One dish image", width="stretch")
        except Exception:
            st.error("The image could not be read. Choose a valid JPG or PNG file.")
            return

    stepper(["Photo", "Confirm", "Portion"], 1)
    foods = nutrition_service.list_foods()
    if foods:
        food = st.selectbox(
            "Confirm or choose the food",
            foods,
            format_func=lambda item: item["name"],
        )
    else:
        food = None
        empty_state(
            "No verified foods available",
            "Food selection will be enabled when an approved nutrition source is connected.",
        )

    with st.container(border=True):
        st.caption("No nutrition data has been loaded into this UI foundation.")
        source_badge(food)

    stepper(["Photo", "Confirm", "Portion"], 2)
    st.number_input("Portion (g)", min_value=1.0, max_value=2000.0, value=120.0, step=5.0)
    recipe_note = st.text_area("Recipe details note (optional)")
    st.button("Calculate", type="primary", disabled=True)
    disclaimer()