from typing import List, Optional
from pydantic import BaseModel, Field

class MessageResponse(BaseModel):
    id: str = Field(..., description="Unique message identifier")
    role: str = Field(..., description="Role of message sender (user/assistant)")
    timestamp: Optional[str] = Field(None, description="ISO 8601 formatted message timestamp")
    content: str = Field(..., description="Text content of the message")


class ChatResponse(BaseModel):
    id: str = Field(..., description="Unique chat identifier")
    chatId: str = Field(..., description="Unique chat identifier")
    title: str = Field(..., description="Title of the chat thread")
    datetime: str = Field(..., description="ISO 8601 formatted date/time of creation")
    lastInteractionTime: str = Field(..., description="ISO 8601 formatted date/time of last interaction")
    participants: List[str] = Field(..., description="List of participant names/roles")
    messages: List[MessageResponse] = Field(..., description="Message history in chronological order")


class AssignedBy(BaseModel):
    id: str
    name: str
    designation: Optional[str] = None


class AssignedTo(BaseModel):
    id: str
    name: str


class RelatedResource(BaseModel):
    id: Optional[str] = None
    label: str
    type: Optional[str] = None
    url: str


class TaskDependency(BaseModel):
    taskId: str
    type: str


class ChecklistItem(BaseModel):
    id: str
    title: str
    completed: bool


class Attachment(BaseModel):
    name: str
    url: str


class HistoryItem(BaseModel):
    timestamp: str
    action: str
    performedBy: str


class TaskMetadata(BaseModel):
    difficulty: Optional[str] = None
    mandatory: Optional[bool] = None
    requiresApproval: Optional[bool] = None
    requiresAcknowledgement: Optional[bool] = None
    aiEnabled: Optional[bool] = None
    version: Optional[str] = None


class TaskChat(BaseModel):
    chatId: str
    lastInteractionTime: str
    messages: List[MessageResponse] = Field(default_factory=list)


class TaskResponse(BaseModel):
    id: str
    title: str
    shortDescription: Optional[str] = None
    longDescription: Optional[str] = None
    status: str
    priority: str
    category: str
    progress: Optional[int] = None
    assignedBy: Optional[AssignedBy] = None
    assignedTo: Optional[AssignedTo] = None
    assignedOn: Optional[str] = None
    startDate: Optional[str] = None
    deadline: Optional[str] = None
    completedOn: Optional[str] = None
    estimatedDuration: Optional[str] = None
    actualDuration: Optional[str] = None
    tags: Optional[List[str]] = Field(default_factory=list)
    relatedResources: Optional[List[RelatedResource]] = Field(default_factory=list)
    dependencies: Optional[List[TaskDependency]] = Field(default_factory=list)
    checklist: Optional[List[ChecklistItem]] = Field(default_factory=list)
    attachments: Optional[List[Attachment]] = Field(default_factory=list)
    taskChat: Optional[TaskChat] = None
    history: Optional[List[HistoryItem]] = Field(default_factory=list)
    metadata: Optional[TaskMetadata] = None


class JourneyResponse(BaseModel):
    id: str = Field(..., description="Unique journey identifier")
    name: str = Field(..., description="Name of the journey")
    description: str = Field(..., description="Detailed description of the journey objective")
    icon: str = Field(..., description="Icon identifier (e.g. rocket, shield)")
    chats: List[ChatResponse] = Field(..., description="Chat threads associated with this journey")
    tasks: List[TaskResponse] = Field(default_factory=list, description="Tasks associated with this journey")


class UserChatResponse(BaseModel):
    id: str = Field(..., description="Unique chat identifier")
    title: str = Field(..., description="Title of the chat thread")
    lastInteractionTime: str = Field(..., description="ISO 8601 formatted date/time of last interaction")
    journeyId: str = Field(..., description="ID of the journey this chat belongs to")
    journeyName: str = Field(..., description="Name of the journey this chat belongs to")


class UserTaskResponse(BaseModel):
    id: str = Field(..., description="Unique task identifier")
    title: str = Field(..., description="Title of the task")
    name: Optional[str] = Field(None, description="Name/title of the task")
    status: Optional[str] = Field(None, description="Current status of the task")
    assignedTime: Optional[str] = Field(None, description="ISO 8601 formatted date/time of assignment")
    assignedOn: Optional[str] = Field(None, description="ISO 8601 formatted date/time of assignment")
    journeyId: Optional[str] = Field(None, description="ID of the journey this task belongs to")
    journeyName: Optional[str] = Field(None, description="Name of the journey this task belongs to")


class CreateChatRequest(BaseModel):
    username: str = Field(..., description="Username of the chat creator")
    journey_id: str = Field(..., description="Journey ID this chat is associated with")
    client_chat_id: str = Field(..., description="Client-side temp chat identifier")
    client_message_id: str = Field(..., description="Client-side temp message identifier")
    message_content: str = Field(..., description="Content of the initial message")


class NewChatMessage(BaseModel):
    id: str = Field(..., description="Message identifier")
    role: str = Field(..., description="Message role or sender username")
    content: str = Field(..., description="Content of the message")
    timestamp: str = Field(..., description="ISO 8601 formatted message timestamp")


class AddedRecord(BaseModel):
    username: str = Field(..., description="Username of the creator")
    journey_id: str = Field(..., description="Journey ID of the chat")
    chat_id: str = Field(..., description="Newly created chat ID")
    messages: List[NewChatMessage] = Field(..., description="List of messages in this new chat")


class CreateChatResponse(BaseModel):
    username: str = Field(..., description="Username")
    journey_id: str = Field(..., description="Journey ID")
    client_chat_id: str = Field(..., description="Client-side temp chat ID")
    client_message_id: str = Field(..., description="Client-side temp message ID")
    message_content: str = Field(..., description="Initial message content")
    added_record: AddedRecord = Field(..., description="The created chat record details")


class CreateMessageRequest(BaseModel):
    username: str = Field(..., description="Username of the message sender")
    journey_id: str = Field(..., description="Journey ID the chat belongs to")
    chat_id: str = Field(..., description="Chat ID the message belongs to")
    client_message_id: str = Field(..., description="Client-side temp message identifier")
    message_content: str = Field(..., description="Content of the message")


class CreateMessageResponse(BaseModel):
    username: str = Field(..., description="Username")
    journey_id: str = Field(..., description="Journey ID")
    chat_id: str = Field(..., description="Chat ID")
    client_message_id: str = Field(..., description="Client-side temp message ID")
    message_content: str = Field(..., description="Message content")
    added_record: AddedRecord = Field(..., description="The created message record details")


class StreamAgentResponseRequest(BaseModel):
    username: str = Field(..., description="Username of the message sender")
    journey_id: str = Field(..., description="Journey ID the chat belongs to")
    client_chat_id: Optional[str] = Field(None, description="Client-side temp chat ID if new chat")
    chat_id: Optional[str] = Field(None, description="Chat ID if existing chat")
    client_message_id: str = Field(..., description="Client-side temp message identifier")
    message_content: str = Field(..., description="Content of the message")
    task_id: Optional[str] = Field(None, description="Task ID the chat belongs to")
