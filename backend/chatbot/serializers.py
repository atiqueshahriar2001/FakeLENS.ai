from rest_framework import serializers
<<<<<<< HEAD
from detection.serializers import DetectionResultSerializer
from .models import Conversation, Message

class MessageSerializer(serializers.ModelSerializer):
=======

from detection.serializers import DetectionResultSerializer

from .models import Conversation, Message


class MessageSerializer(serializers.ModelSerializer):
    """
    A turn plus its analysis, if it has one.

    The frontend reads `detection_result.explanation` straight off an
    assistant message, so the nesting here is deliberate.
    """

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    detection_result = DetectionResultSerializer(read_only=True)

    class Meta:
        model = Message
        fields = ("id", "role", "content", "created_at", "detection_result")
        read_only_fields = ("id", "role", "created_at", "detection_result")

<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
class MessageCreateSerializer(serializers.Serializer):
    content = serializers.CharField(trim_whitespace=False)
    model = serializers.CharField(required=False, allow_blank=True)

    def validate_content(self, value):
        from detection.preprocessing import max_chars

        value = value.strip()
        if not value:
            raise serializers.ValidationError("A message cannot be empty.")
        limit = max_chars()
        if len(value) > limit:
            raise serializers.ValidationError(
                f"That is {len(value)} characters. The limit is {limit}."
            )
        return value

<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
class ConversationSerializer(serializers.ModelSerializer):
    message_count = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = ("id", "title", "created_at", "updated_at", "message_count")
        read_only_fields = ("id", "created_at", "updated_at", "message_count")

    def get_message_count(self, obj):
<<<<<<< HEAD
        annotated = getattr(obj, "message_count_annotated", None)
        return annotated if annotated is not None else obj.messages.count()

=======
        
        annotated = getattr(obj, "message_count_annotated", None)
        return annotated if annotated is not None else obj.messages.count()


>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
class ConversationDetailSerializer(ConversationSerializer):
    messages = MessageSerializer(many=True, read_only=True)

    class Meta(ConversationSerializer.Meta):
        fields = ConversationSerializer.Meta.fields + ("messages",)
