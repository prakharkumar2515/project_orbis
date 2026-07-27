/**
 * API Configuration Module
 * Dynamically resolves backend base URL from environment variables.
 * Supports VITE_API_URL or VITE_BACKEND_URL with fallback to http://localhost:8000.
 */
export const API_BASE_URL = (
  import.meta.env.VITE_API_URL ||
  import.meta.env.VITE_BACKEND_URL ||
  'http://localhost:8000'
).replace(/\/+$/, '');

export const API_ENDPOINTS = {
  LOGIN: `${API_BASE_URL}/api/v1/auth/login`,
  USER_JOURNEYS: `${API_BASE_URL}/api/v1/journey/user-journeys`,
  USER_CHATS: `${API_BASE_URL}/api/v1/journey/user-chats`,
  USER_TASKS: `${API_BASE_URL}/api/v1/journey/user-tasks`,
  TASK_DETAILS: `${API_BASE_URL}/api/v1/journey/task-details`,
  JOURNEY_DATA: `${API_BASE_URL}/api/v1/journey/journey-data`,
  CHAT_MESSAGES: `${API_BASE_URL}/api/v1/journey/chat-messages`,
  DELETE_CHAT: `${API_BASE_URL}/api/v1/journey/delete-chat`,
  STREAM_RESPONSE: `${API_BASE_URL}/api/v1/journey/stream-agent-response`,
};
