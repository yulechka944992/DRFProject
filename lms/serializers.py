from rest_framework.serializers import ModelSerializer, SerializerMethodField

from lms.validators import YouTubeURLValidator
from lms.models import Course, Lesson, Subscription


class LessonSerializer(ModelSerializer):
    class Meta:
        model = Lesson
        fields = "__all__"
        validators = [YouTubeURLValidator(field="video_url")]


class CourseSerializer(ModelSerializer):
    lessons_count = SerializerMethodField()

    lessons = LessonSerializer(many=True, read_only=True)

    is_subscribed = SerializerMethodField()

    class Meta:
        model = Course
        fields = (
            "id",
            "title",
            "preview",
            "description",
            "lessons_count",
            "lessons",
            "is_subscribed",
            "owner",
        )

    def get_lessons_count(self, obj):
        return obj.lessons.count()

    def get_is_subscribed(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return False
        return Subscription.objects.filter(user=request.user, course=obj).exists()
