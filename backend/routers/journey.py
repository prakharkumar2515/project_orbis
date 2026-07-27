from typing import List
from fastapi import APIRouter, Depends, status, HTTPException
from fastapi.responses import StreamingResponse

from dependencies import get_journey_service
from services.journey_service import JourneyService
from schema.journey import JourneyResponse, UserChatResponse, UserTaskResponse, CreateChatRequest, CreateChatResponse, CreateMessageRequest, CreateMessageResponse, StreamAgentResponseRequest

router = APIRouter(prefix="/journey", tags=["Journeys"])


# @router.get("", response_model=List[JourneyResponse], status_code=status.HTTP_200_OK)
# async def get_journeys(
#     journey_service: BaseJourneyService = Depends(get_journey_service),
# ):
#     """Retrieve all user journeys, including complete chat histories and normalized messages."""
#     return await journey_service.get_all_journeys()


@router.get("/user-chats", response_model=List[UserChatResponse], status_code=status.HTTP_200_OK)
async def get_user_chats(
    username: str,
    journey_service: JourneyService = Depends(get_journey_service),
):
    """Retrieve all chat summaries for a given user, based on their journey visibility and participant mapping."""
    return await journey_service.get_user_chats(username)


@router.get("/user-tasks", response_model=List[UserTaskResponse], status_code=status.HTTP_200_OK)
async def get_user_tasks(
    username: str,
    journey_service: JourneyService = Depends(get_journey_service),
):
    """Retrieve all task summaries for a given user, based on their journey visibility and assignment mapping."""
    return await journey_service.get_user_tasks(username)


@router.get("/user-journeys", response_model=List[JourneyResponse], status_code=status.HTTP_200_OK)
async def get_user_journeys(
    username: str,
    journey_service: JourneyService = Depends(get_journey_service),
):
    """Retrieve all journeys for a given user, including their resolved chats and tasks."""
    return await journey_service.get_user_journeys(username)


@router.get("/journey-data", status_code=status.HTTP_200_OK)
async def get_journey_data(
    username: str,
    journey_id: str,
    journey_service: JourneyService = Depends(get_journey_service),
):
    """Retrieve chats and messages for a specific journey."""
    return await journey_service.get_journey_chats_and_messages(username, journey_id)


@router.get("/chat-messages", status_code=status.HTTP_200_OK)
async def get_chat_messages(
    chat_id: str,
    journey_service: JourneyService = Depends(get_journey_service),
):
    """Retrieve messages for a specific chat."""
    return await journey_service.get_chat_messages(chat_id)


@router.get("/task-details", status_code=status.HTTP_200_OK)
async def get_task_details(
    task_id: str,
    journey_service: JourneyService = Depends(get_journey_service),
):
    """Retrieve complete details for a specific task."""
    return await journey_service.get_task_details(task_id)


@router.post("/create-chat", response_model=CreateChatResponse, status_code=status.HTTP_201_CREATED)
async def create_chat(
    request: CreateChatRequest,
    journey_service: JourneyService = Depends(get_journey_service),
):
    """Create a new chat session and its first message after validating journey access."""
    try:
        return await journey_service.create_chat_record(
            username=request.username,
            journey_id=request.journey_id,
            client_chat_id=request.client_chat_id,
            client_message_id=request.client_message_id,
            message_content=request.message_content
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )


@router.post("/create-message", response_model=CreateMessageResponse, status_code=status.HTTP_201_CREATED)
async def create_message(
    request: CreateMessageRequest,
    journey_service: JourneyService = Depends(get_journey_service),
):
    """Create a new message in an existing chat thread after validating journey access."""
    try:
        return await journey_service.create_message_record(
            username=request.username,
            journey_id=request.journey_id,
            chat_id=request.chat_id,
            client_message_id=request.client_message_id,
            message_content=request.message_content
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )


@router.post("/stream-agent-response")
async def stream_agent_response(
    request: StreamAgentResponseRequest,
    journey_service: JourneyService = Depends(get_journey_service),
):
    """Orchestrate chat/message storage and stream mock agent response via SSE."""
    try:
        # 1. Orchestrate initial setup (access check, chat/message DB creation)
        chat_id, user_message_id, assistant_message_id, assistant_timestamp = await journey_service.orchestrate_stream_setup(
            username=request.username,
            journey_id=request.journey_id,
            client_chat_id=request.client_chat_id,
            chat_id=request.chat_id,
            client_message_id=request.client_message_id,
            message_content=request.message_content
        )

        # 2. Return SSE streaming response using the async generator
        return StreamingResponse(
            journey_service.get_streaming_agent_response(
                chat_id=chat_id,
                assistant_message_id=assistant_message_id,
                assistant_timestamp=assistant_timestamp,
                message_content=request.message_content,
                journey_id=request.journey_id,
                task_id=request.task_id
            ),
            media_type="text/event-stream"
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )


@router.delete("/delete-chat", status_code=status.HTTP_200_OK)
async def delete_chat(
    username: str,
    chat_id: str,
    journey_service: JourneyService = Depends(get_journey_service),
):
    """Delete a chat and all associated messages if user has access."""
    try:
        return await journey_service.delete_user_chat(username=username, chat_id=chat_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )

