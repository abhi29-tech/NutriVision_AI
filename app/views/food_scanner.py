from io import BytesIO
from PIL import Image, ImageOps
import streamlit as st

from app.components import page_header, stepper, notice, temp_badge, source_badge, disclaimer


def render() -> None:
    page_header("Scan food", "Upload or photograph one Indian dish.")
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
            st.image(pil_image, caption="One dish image", use_container_width=True)
        except Exception:
            st.error("The image could not be read. Choose a valid JPG or PNG file.")
            return

    stepper(["Photo", "Confirm", "Portion"], 1)
    st.selectbox(
        "Confirm or choose the food",
        ["Choose a food", "Banana (ripe)", "Apple", "Milk", "Dal"],
    )

    st.markdown('<div class="nv-panel">', unsafe_allow_html=True)
    st.caption("No nutrition data has been loaded into this UI foundation.")
    source_badge({"has_data": False})
    st.markdown("</div>", unsafe_allow_html=True)

    stepper(["Photo", "Confirm", "Portion"], 2)
    grams = st.number_input("Portion (g)", min_value=0.0, max_value=5000.0, value=120.0, step=5.0)
    recipe_note = st.text_area("Recipe details note (optional)")
    if st.button("Calculate", type="primary", disabled=not image):
        if grams <= 0:
            st.error("Portion must be between 1 g and 2,000 g.")
        elif grams > 2000:
            st.error("Portion must be between 1 g and 2,000 g.")
        else:
            st.session_state.pop("scanner_pending", None)
            st.switch_page("nutrition-result")
    disclaimer()