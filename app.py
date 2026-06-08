import streamlit as st
from PIL import Image
from io import BytesIO
import zipfile

st.set_page_config(
    page_title="Compresseur d'images",
    page_icon="🖼️",
    layout="wide"
)

st.title("🖼️ Compresseur d'images")
st.write("Importez une ou plusieurs images puis téléchargez-les compressées.")

quality = st.slider(
    "Qualité de compression",
    min_value=1,
    max_value=100,
    value=70
)

uploaded_files = st.file_uploader(
    "Sélectionnez vos images",
    type=["jpg", "jpeg", "png", "webp"],
    accept_multiple_files=True
)

if uploaded_files:

    st.subheader("Informations")

    total_original_size = sum(len(file.getvalue()) for file in uploaded_files)

    st.write(f"Nombre d'images : {len(uploaded_files)}")
    st.write(f"Taille totale d'origine : {total_original_size / 1024:.1f} Ko")

    progress_bar = st.progress(0)

    zip_buffer = BytesIO()
    total_compressed_size = 0

    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:

        for i, uploaded_file in enumerate(uploaded_files):

            try:
                img = Image.open(uploaded_file)

                if img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")

                compressed_buffer = BytesIO()

                base_name = uploaded_file.name.rsplit(".", 1)[0]

                img.save(
                    compressed_buffer,
                    format="JPEG",
                    optimize=True,
                    quality=quality
                )

                compressed_data = compressed_buffer.getvalue()

                total_compressed_size += len(compressed_data)

                zip_file.writestr(
                    f"{base_name}_compressed.jpg",
                    compressed_data
                )

            except Exception as e:
                st.error(f"Erreur avec {uploaded_file.name} : {e}")

            progress_bar.progress(int((i + 1) / len(uploaded_files) * 100))

    st.success("Compression terminée ✅")

    reduction = (
        (1 - total_compressed_size / total_original_size) * 100
        if total_original_size > 0
        else 0
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Taille originale",
            f"{total_original_size / 1024:.1f} Ko"
        )

    with col2:
        st.metric(
            "Taille compressée",
            f"{total_compressed_size / 1024:.1f} Ko"
        )

    with col3:
        st.metric(
            "Réduction",
            f"{reduction:.1f}%"
        )

    st.download_button(
        label="📥 Télécharger les images compressées",
        data=zip_buffer.getvalue(),
        file_name="images_compressees.zip",
        mime="application/zip"
    )