from pathlib import Path


BASE_FOLDER = Path("extracted_text")


def save_extracted_text(
    category: str,
    filename: str,
    text: str,
) -> str:
    """
    Save extracted text as a .txt file.
    """

    category_folder = BASE_FOLDER / category

    category_folder.mkdir(
        parents=True,
        exist_ok=True,
    )

    txt_filename = Path(filename).stem + ".txt"

    output_path = category_folder / txt_filename

    output_path.write_text(
        text,
        encoding="utf-8",
    )

    return str(output_path)