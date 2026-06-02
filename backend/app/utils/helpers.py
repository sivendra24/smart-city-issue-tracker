from pathlib import Path
from uuid import uuid4

from flask import current_app
from werkzeug.utils import secure_filename


def save_issue_image(image):
    if not image or image.filename == "":
        return None

    extension = image.filename.rsplit(".", 1)[-1].lower()
    if extension not in ["jpg", "jpeg", "png", "gif", "webp"]:
        return None

    filename = secure_filename(str(uuid4()) + "." + extension)
    upload_folder = Path(current_app.config["UPLOAD_FOLDER"])
    upload_folder.mkdir(parents=True, exist_ok=True)
    image.save(upload_folder / filename)

    return "/static/uploads/issue_images/" + filename
