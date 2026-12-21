from urllib.parse import urlparse
from rest_framework.exceptions import ValidationError


class YouTubeURLValidator:
    def __init__(self, field="video_url"):
        self.field = field

    def __call__(self, attrs):
        value = attrs.get(self.field)
        if not value:
            return

        parsed = urlparse(value)
        domain = parsed.netloc.lower()
        allowed_domains = (
            "youtube.com",
            "www.youtube.com",
            "m.youtube.com",
            "youtu.be",
        )
        if not any(
            domain == allowed or domain.endswith("." + allowed)
            for allowed in allowed_domains
        ):
            raise ValidationError(
                {self.field: "Ссылки разрешены только на youtube.com"}
            )
