"""Tool for proactive outbound delivery."""

from __future__ import annotations

from mybot_deep.core.events import OutboundEvent


def create_post_message_tool(context, session_id: str):
    async def post_message(content: str) -> str:
        """Queue outbound message for delivery channels."""
        await context.eventbus.publish(
            OutboundEvent(session_id=session_id, source="agent:post_message", content=content)
        )
        return "Message queued for delivery"

    return post_message

