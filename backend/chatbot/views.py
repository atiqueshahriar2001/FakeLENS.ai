from django.db.models import Count, Prefetch
from rest_framework import status, viewsets
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
<<<<<<< HEAD
from config.throttling import DetectionThrottle
=======

from config.throttling import DetectionThrottle

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
from .models import Conversation, Message
from .orchestration import handle_user_message
from .serializers import (
    ConversationDetailSerializer,
    ConversationSerializer,
    MessageCreateSerializer,
    MessageSerializer,
)

<<<<<<< HEAD
class OwnedConversationMixin:
=======

class OwnedConversationMixin:
    """Every lookup is filtered by the requesting user, so IDs cannot be probed."""

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    permission_classes = [IsAuthenticated]

    def owned_conversations(self):
        return Conversation.objects.filter(user=self.request.user)

<<<<<<< HEAD
class ConversationViewSet(OwnedConversationMixin, viewsets.ModelViewSet):
=======

class ConversationViewSet(OwnedConversationMixin, viewsets.ModelViewSet):
    """
    GET/POST   /api/chat/conversations/
    GET/PATCH/DELETE /api/chat/conversations/{id}/
    """

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    def get_queryset(self):
        qs = self.owned_conversations().annotate(
            message_count_annotated=Count("messages")
        ).order_by("-updated_at", "-id")
        if self.action == "retrieve":
            qs = qs.prefetch_related(
                Prefetch(
                    "messages",
                    queryset=Message.objects.select_related(
                        "detection_result__explanation"
                    ).order_by("created_at", "id"),
                )
            )
        return qs

    def get_serializer_class(self):
        return ConversationDetailSerializer if self.action == "retrieve" else ConversationSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def update(self, request, *args, **kwargs):
<<<<<<< HEAD
        kwargs["partial"] = True
        return super().update(request, *args, **kwargs)

class MessageListCreateView(OwnedConversationMixin, ListAPIView):
=======
        kwargs["partial"] = True  
        return super().update(request, *args, **kwargs)


class MessageListCreateView(OwnedConversationMixin, ListAPIView):
    """
    GET  /api/chat/conversations/{id}/messages/  -> the full thread
    POST /api/chat/conversations/{id}/messages/  -> { user_message, assistant_message, meta }

    The POST runs the whole pipeline: classify, explain, generate.
    """

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    serializer_class = MessageSerializer

    def get_throttles(self):
        return [DetectionThrottle()] if self.request.method == "POST" else super().get_throttles()

    def get_conversation(self):
        from django.shortcuts import get_object_or_404

        return get_object_or_404(self.owned_conversations(), pk=self.kwargs["conversation_id"])

    def get_queryset(self):
        return (
            Message.objects.filter(conversation=self.get_conversation())
            .select_related("detection_result__explanation")
            .order_by("created_at", "id")
        )

    def post(self, request, *args, **kwargs):
        conversation = self.get_conversation()
        payload = MessageCreateSerializer(data=request.data)
        payload.is_valid(raise_exception=True)

        user_message, assistant_message, meta = handle_user_message(
            conversation,
            payload.validated_data["content"],
            requested_model=payload.validated_data.get("model") or "auto",
        )

<<<<<<< HEAD
=======
        
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        assistant_message = (
            Message.objects.select_related("detection_result__explanation")
            .get(pk=assistant_message.pk)
        )
        return Response(
            {
                "user_message": MessageSerializer(user_message).data,
                "assistant_message": MessageSerializer(assistant_message).data,
                "conversation": ConversationSerializer(conversation).data,
                "meta": meta,
            },
            status=status.HTTP_201_CREATED,
        )
