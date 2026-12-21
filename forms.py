from flask_wtf import FlaskForm
import wtforms
from wtforms.validators import DataRequired


class URLForm(FlaskForm):
    urls = wtforms.TextAreaField("Enter YouTube URLs", validators=[DataRequired()])
    bit = wtforms.SelectField(
        "Choose bitrate:",
        choices=[("192k", "192k"), ("256k", "256k"), ("320k", "320k")],
        default="256k",
    )
    download_type = wtforms.SelectField(
        "Download type:",
        choices=[("audio", "Audio only"), ("video", "Video only"), ("both", "Both (Video + Audio)")],
        default="audio",
    )
    run = wtforms.SubmitField("Run")


class DLForm(FlaskForm):
    dl = wtforms.SubmitField("Download")
