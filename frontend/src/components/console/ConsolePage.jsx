import { useState, useEffect } from 'react';
import ConsoleSidebar from './ConsoleSidebar';
import ConsoleWorkspace from './ConsoleWorkspace';
import JourneyWorkspace from './JourneyWorkspace';
import { API_ENDPOINTS } from '../../config/api';
import styles from './ConsolePage.module.css';

/**
 * SVG Graphics for Empty States
 */
const AllTasksCompletedGraphic = () => (
  <svg width="200" height="200" viewBox="0 0 200 200" fill="none" xmlns="http://www.w3.org/2000/svg" style={{ marginBottom: '24px' }}>
    <defs>
      <linearGradient id="taskGrad1" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stopColor="rgba(16, 185, 129, 0.2)" />
        <stop offset="100%" stopColor="rgba(16, 185, 129, 0.0)" />
      </linearGradient>
      <linearGradient id="taskGrad2" x1="100%" y1="100%" x2="0%" y2="0%">
        <stop offset="0%" stopColor="rgba(16, 185, 129, 0.8)" />
        <stop offset="100%" stopColor="rgba(16, 185, 129, 0.2)" />
      </linearGradient>
      <filter id="taskGlow" x="-20%" y="-20%" width="140%" height="140%">
        <feGaussianBlur stdDeviation="20" result="blur" />
        <feComposite in="SourceGraphic" in2="blur" operator="over" />
      </filter>
    </defs>
    
    <circle cx="100" cy="100" r="70" fill="url(#taskGrad1)" filter="url(#taskGlow)" />
    <circle cx="100" cy="100" r="45" fill="url(#taskGrad2)" />
    <path d="M78 102 L92 116 L125 80" stroke="#ffffff" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round" />
    
    {/* Floating elements */}
    <circle cx="40" cy="50" r="5" fill="rgba(16, 185, 129, 0.6)" />
    <circle cx="165" cy="135" r="3" fill="rgba(16, 185, 129, 0.4)" />
    <path d="M150 40 L150 50 M145 45 L155 45" stroke="rgba(16, 185, 129, 0.7)" strokeWidth="2" strokeLinecap="round" />
    <path d="M50 155 L50 163 M46 159 L54 159" stroke="rgba(16, 185, 129, 0.7)" strokeWidth="2" strokeLinecap="round" />
  </svg>
);

const NoChatsGraphic = () => (
  <svg width="200" height="200" viewBox="0 0 200 200" fill="none" xmlns="http://www.w3.org/2000/svg" style={{ marginBottom: '24px' }}>
    <defs>
      <linearGradient id="chatGrad1" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stopColor="var(--color-bg-tertiary)" />
        <stop offset="100%" stopColor="var(--color-bg-secondary)" />
      </linearGradient>
      <linearGradient id="chatGrad2" x1="100%" y1="0%" x2="0%" y2="100%">
        <stop offset="0%" stopColor="var(--color-text-link)" stopOpacity="0.4" />
        <stop offset="100%" stopColor="var(--color-text-link)" stopOpacity="0.0" />
      </linearGradient>
      <filter id="chatGlow" x="-20%" y="-20%" width="140%" height="140%">
        <feGaussianBlur stdDeviation="15" result="blur" />
        <feComposite in="SourceGraphic" in2="blur" operator="over" />
      </filter>
    </defs>
    
    <circle cx="100" cy="100" r="70" fill="url(#chatGrad2)" filter="url(#chatGlow)" />
    <path d="M135 70C135 56.1929 123.807 45 110 45H70C56.1929 45 45 56.1929 45 70V95C45 108.807 56.1929 120 70 120H82L105 140L107 120H110C123.807 120 135 108.807 135 95V70Z" fill="url(#chatGrad1)" stroke="var(--color-border-soft)" strokeWidth="2" />
    <path d="M155 85C155 75.6112 147.389 68 138 68V95C138 111.569 124.569 125 108 125H102C102 134.389 109.611 142 119 142H128L145 156L147 142H149C158.389 142 166 134.389 166 125V85H155Z" fill="var(--color-bg-secondary)" opacity="0.6" stroke="var(--color-border-soft)" strokeWidth="1.5" />
    
    {/* Typing dots */}
    <circle cx="70" cy="82" r="3.5" fill="var(--color-text-secondary)" />
    <circle cx="90" cy="82" r="3.5" fill="var(--color-text-secondary)" />
    <circle cx="110" cy="82" r="3.5" fill="var(--color-text-secondary)" />
    
    {/* Floating elements */}
    <circle cx="35" cy="135" r="4" fill="var(--color-text-link)" opacity="0.4" />
    <path d="M165 45 L165 53 M161 49 L169 49" stroke="var(--color-text-link)" strokeWidth="2" strokeLinecap="round" opacity="0.6" />
  </svg>
);

/**
 * ConsolePage — The main application shell after login.
 * Composes the sidebar and main workspace side-by-side.
 */
const ConsolePage = () => {
  const [activeTab, setActiveTab] = useState('chat'); // 'chat' | 'tasks'
  const [journeys, setJourneys] = useState([]);
  const [userChats, setUserChats] = useState([]);
  const [userTasks, setUserTasks] = useState([]);
  const [selectedJourneyId, setSelectedJourneyId] = useState('');
  const [selectedChatId, setSelectedChatId] = useState('');
  const [selectedTaskId, setSelectedTaskId] = useState('');
  const [archivedTaskIds, setArchivedTaskIds] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isStreaming, setIsStreaming] = useState(false);
  const [isContentLoading, setIsContentLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchWorkspaceData = async () => {
      try {
        const userJson = localStorage.getItem('orbis_user');
        if (!userJson) {
          setError('No active user session found. Please log in.');
          setIsLoading(false);
          return;
        }
        const user = JSON.parse(userJson);
        const username = user.username;
        const headers = {
          'Authorization': `Bearer ${localStorage.getItem('orbis_token')}`,
        };

        const [journeysRes, chatsRes, tasksRes] = await Promise.all([
          fetch(`${API_ENDPOINTS.USER_JOURNEYS}?username=${username}`, { headers }),
          fetch(`${API_ENDPOINTS.USER_CHATS}?username=${username}`, { headers }),
          fetch(`${API_ENDPOINTS.USER_TASKS}?username=${username}`, { headers }),
        ]);

        if (journeysRes.ok && chatsRes.ok && tasksRes.ok) {
          const journeysData = await journeysRes.json();
          const chatsData = await chatsRes.json();
          const tasksData = await tasksRes.json();

          setJourneys(journeysData);
          setUserChats(chatsData);
          setUserTasks(tasksData);

          if (journeysData.length > 0) {
            setSelectedJourneyId('my_space');
            setSelectedChatId('');
            setSelectedTaskId('');
          }
        } else {
          setError('Failed to load workspace data from server.');
        }
      } catch (err) {
        console.error(err);
        setError('Connection to backend failed. Please ensure the backend is running.');
      } finally {
        setIsLoading(false);
      }
    };

    fetchWorkspaceData();
  }, []);

  const fetchTaskDetails = async (taskId) => {
    setIsContentLoading(true);
    try {
      const headers = {
        'Authorization': `Bearer ${localStorage.getItem('orbis_token')}`,
      };
      const response = await fetch(`${API_ENDPOINTS.TASK_DETAILS}?task_id=${taskId}`, { headers });
      if (response.ok) {
        const details = await response.json();
        setUserTasks((prevTasks) =>
          prevTasks.map((t) => (t.id === taskId ? { ...t, ...details } : t))
        );
      }
    } catch (err) {
      console.error("Failed to fetch task details:", err);
    } finally {
      setIsContentLoading(false);
    }
  };

  const fetchJourneyData = async (journeyId) => {
    setIsContentLoading(true);
    try {
      const userJson = localStorage.getItem('orbis_user');
      if (!userJson) return;
      const user = JSON.parse(userJson);
      const username = user.username;
      const headers = {
        'Authorization': `Bearer ${localStorage.getItem('orbis_token')}`,
      };

      const response = await fetch(`${API_ENDPOINTS.JOURNEY_DATA}?username=${username}&journey_id=${journeyId}`, { headers });
      if (response.ok) {
        const data = await response.json();
        
        // Update chats state
        setUserChats((prevChats) => {
          const otherChats = prevChats.filter((c) => c.journeyId !== journeyId);
          return [...otherChats, ...data.chats];
        });

        // Update tasks state
        setUserTasks((prevTasks) => {
          const otherTasks = prevTasks.filter((t) => t.journeyId !== journeyId);
          return [...otherTasks, ...data.tasks];
        });

        // Auto-select first chat
        if (data.chats && data.chats.length > 0) {
          setSelectedChatId(data.chats[0].id);
        } else {
          setSelectedChatId('');
        }

        // Auto-select first active task
        const activeJTasks = (data.tasks || []).filter((t) => !archivedTaskIds.includes(t.id));
        if (activeJTasks.length > 0) {
          const firstTaskId = activeJTasks[0].id;
          setSelectedTaskId(firstTaskId);
          fetchTaskDetails(firstTaskId);
        } else {
          setSelectedTaskId('');
        }
      }
    } catch (err) {
      console.error("Failed to fetch journey chats and messages:", err);
    } finally {
      setIsContentLoading(false);
    }
  };

  const handleSelectJourney = (journeyId) => {
    setSelectedJourneyId(journeyId);
    if (journeyId === 'my_space') {
      setSelectedChatId('');
      setSelectedTaskId('');
      return;
    }
    
    fetchJourneyData(journeyId);
  };

  const handleSelectChat = async (chatId) => {
    setSelectedChatId(chatId);
    const chatItem = userChats.find((c) => c.id === chatId);
    if (chatItem) {
      setSelectedJourneyId(chatItem.journeyId);

      if (!chatItem.messages || chatItem.messages.length === 0) {
        setIsContentLoading(true);
        try {
          const headers = {
            'Authorization': `Bearer ${localStorage.getItem('orbis_token')}`,
          };
          const response = await fetch(`${API_ENDPOINTS.CHAT_MESSAGES}?chat_id=${chatId}`, { headers });
          if (response.ok) {
            const msgs = await response.json();
            setUserChats((prevChats) =>
              prevChats.map((c) => (c.id === chatId ? { ...c, messages: msgs } : c))
            );
          }
        } catch (err) {
          console.error("Failed to fetch chat messages:", err);
        } finally {
          setIsContentLoading(false);
        }
      }
    }
  };

  const handleSelectTask = (taskId) => {
    setSelectedTaskId(taskId);
    const taskItem = userTasks.find((t) => t.id === taskId);
    if (taskItem) {
      setSelectedJourneyId(taskItem.journeyId);
      // Fetch details if not yet resolved
      if (!taskItem.resources || !taskItem.taskChat) {
        fetchTaskDetails(taskId);
      }
    }
  };

  const handleArchiveTask = (taskId) => {
    setArchivedTaskIds((prev) => [...prev, taskId]);
    if (selectedTaskId === taskId) {
      const remainingTasks = userTasks.filter(
        (t) => t.journeyId === selectedJourneyId && t.id !== taskId && !archivedTaskIds.includes(t.id)
      );
      if (remainingTasks.length > 0) {
        setSelectedTaskId(remainingTasks[0].id);
      } else {
        setSelectedTaskId('');
      }
    }
  };

  const handleDeleteChat = async (chatId) => {
    const userJson = localStorage.getItem('orbis_user');
    const username = userJson ? JSON.parse(userJson).username : 'admin';

    try {
      const headers = {
        'Authorization': `Bearer ${localStorage.getItem('orbis_token')}`,
      };
      const response = await fetch(`${API_ENDPOINTS.DELETE_CHAT}?username=${username}&chat_id=${chatId}`, {
        method: 'DELETE',
        headers,
      });

      if (response.ok) {
        setUserChats((prevChats) => prevChats.filter((c) => c.id !== chatId));
        if (selectedChatId === chatId) {
          setSelectedChatId('');
        }
      } else {
        console.error("Failed to delete chat:", await response.text());
      }
    } catch (err) {
      console.error("Error deleting chat:", err);
    }
  };

  const handleNewChat = () => {
    let journeyId = selectedJourneyId;
    if (!journeyId || journeyId === 'my_space') {
      journeyId = 'emp_001_space'; // "Private" space by default
    }

    const journey = journeys.find((j) => j.id === journeyId);
    const journeyName = journey ? journey.name : 'Private';

    const newChatId = `chat_${Date.now()}`;
    const newChat = {
      id: newChatId,
      title: 'New Chat Thread',
      lastInteractionTime: new Date().toISOString(),
      journeyId: journeyId,
      journeyName: journeyName,
      messages: [],
    };

    setUserChats((prevChats) => [newChat, ...prevChats]);
    setSelectedChatId(newChatId);
    setActiveTab('chat');
    setSelectedJourneyId(journeyId);
  };

  const handleSendMessage = async (chatId, messageContent, taskId = null) => {
    setIsStreaming(true);
    const clientMsgId = `m-${Date.now()}`;
    const localMsg = {
      id: clientMsgId,
      role: 'user',
      content: messageContent,
      timestamp: new Date().toISOString(),
    };

    // Update local state messages first
    if (taskId) {
      setUserTasks((prevTasks) =>
        prevTasks.map((t) =>
          t.id === taskId
            ? {
                ...t,
                taskChat: {
                  ...t.taskChat,
                  messages: [...(t.taskChat?.messages || []), localMsg],
                },
              }
            : t
        )
      );
    } else {
      setUserChats((prevChats) =>
        prevChats.map((c) =>
          c.id === chatId ? { ...c, messages: [...(c.messages || []), localMsg] } : c
        )
      );
    }

    try {
      const userJson = localStorage.getItem('orbis_user');
      const username = userJson ? JSON.parse(userJson).username : 'admin';
      const chatItem = userChats.find((c) => c.id === chatId);
      const taskItem = userTasks.find((t) => t.id === taskId);
      const journeyId = taskItem ? taskItem.journeyId : (chatItem ? chatItem.journeyId : 'emp_001_space');
      const isNewChat = chatId.startsWith('chat_');

      const body = {
        username,
        journey_id: journeyId,
        client_message_id: clientMsgId,
        message_content: messageContent,
      };

      if (isNewChat) {
        body.client_chat_id = chatId;
      } else {
        body.chat_id = chatId;
      }

      if (taskId) {
        body.task_id = taskId;
      }

      const headers = {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${localStorage.getItem('orbis_token')}`,
      };

      const response = await fetch(API_ENDPOINTS.STREAM_RESPONSE, {
        method: 'POST',
        headers,
        body: JSON.stringify(body),
      });

      if (!response.ok) throw new Error("Stream connection failed");

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      let assistantMsgId = `orbis-temp-${Date.now()}`;
      let resolvedChatId = chatId;
      let hasInitializedAssistant = false;

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n\n');
        buffer = lines.pop();

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const dataStr = line.slice(6).trim();
            if (dataStr === '[DONE]') break;

            try {
              const payload = JSON.parse(dataStr);
              const { content, id: assistantRealId, chat_id: dbChatId, timestamp } = payload;

              if (!hasInitializedAssistant) {
                hasInitializedAssistant = true;
                assistantMsgId = assistantRealId;

                if (taskId) {
                  setUserTasks((prevTasks) =>
                    prevTasks.map((t) => {
                      if (t.id === taskId) {
                        const cleanMsgs = (t.taskChat?.messages || []).map((m) =>
                          m.id === clientMsgId ? { ...m, timestamp: new Date().toISOString() } : m
                        );
                        return {
                          ...t,
                          taskChat: {
                            ...t.taskChat,
                            chatId: dbChatId,
                            messages: [
                              ...cleanMsgs,
                              {
                                id: assistantMsgId,
                                role: 'assistant',
                                content: content,
                                timestamp: timestamp,
                              },
                            ],
                          },
                        };
                      }
                      return t;
                    })
                  );
                } else {
                  setUserChats((prevChats) =>
                    prevChats.map((c) => {
                      if (c.id === resolvedChatId) {
                        const cleanMsgs = (c.messages || []).map((m) =>
                          m.id === clientMsgId ? { ...m, timestamp: new Date().toISOString() } : m
                        );
                        return {
                          ...c,
                          id: dbChatId,
                          title: isNewChat ? messageContent.substring(0, 50) : c.title,
                          messages: [
                            ...cleanMsgs,
                            {
                              id: assistantMsgId,
                              role: 'assistant',
                              content: content,
                              timestamp: timestamp,
                            },
                          ],
                        };
                      }
                      return c;
                    })
                  );
                }

                resolvedChatId = dbChatId;
                if (!taskId) {
                  setSelectedChatId(dbChatId);
                }
              } else {
                if (taskId) {
                  setUserTasks((prevTasks) =>
                    prevTasks.map((t) => {
                      if (t.id === taskId) {
                        return {
                          ...t,
                          taskChat: {
                            ...t.taskChat,
                            messages: (t.taskChat?.messages || []).map((m) =>
                              m.id === assistantMsgId ? { ...m, content: m.content + content } : m
                            ),
                          },
                        };
                      }
                      return t;
                    })
                  );
                } else {
                  setUserChats((prevChats) =>
                    prevChats.map((c) => {
                      if (c.id === resolvedChatId) {
                        return {
                          ...c,
                          messages: (c.messages || []).map((m) =>
                            m.id === assistantMsgId ? { ...m, content: m.content + content } : m
                          ),
                        };
                      }
                      return c;
                    })
                  );
                }
              }
            } catch (err) {
              console.error("Failed to parse stream packet:", err);
            }
          }
        }
      }
    } catch (err) {
      console.error("Error streaming agent response:", err);
    } finally {
      setIsStreaming(false);
    }
  };

  const selectedJourney = journeys.find((j) => j.id === selectedJourneyId);

  // Gather chats globally or filtered by selected journey
  let chats = [];
  if (selectedJourney && selectedJourneyId !== 'my_space') {
    chats = userChats.filter((c) => c.journeyId === selectedJourneyId);
  } else {
    chats = [...userChats];
  }
  chats.sort((a, b) => {
    const dateA = a.lastInteractionTime ? new Date(a.lastInteractionTime).getTime() : 0;
    const dateB = b.lastInteractionTime ? new Date(b.lastInteractionTime).getTime() : 0;
    return dateB - dateA;
  });

  // Gather tasks globally or filtered by selected journey
  let tasks = [];
  if (selectedJourney && selectedJourneyId !== 'my_space') {
    tasks = userTasks.filter((t) => t.journeyId === selectedJourneyId);
  } else {
    tasks = [...userTasks];
  }

  const activeTasks = tasks.filter((t) => !archivedTaskIds.includes(t.id));
  const selectedChat = chats.find((c) => c.id === selectedChatId);
  const selectedTask = activeTasks.find((t) => t.id === selectedTaskId) || (selectedJourneyId && selectedJourneyId !== 'my_space' ? activeTasks[0] : undefined);

  if (isLoading) {
    return (
      <div className={styles.loading_screen}>
        <div className={styles.spinner} />
        <p>Loading Orbis Workspace…</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className={styles.error_screen}>
        <h2>Connection Error</h2>
        <p>{error}</p>
        <button onClick={() => window.location.reload()} className={styles.retry_btn}>
          Retry Connection
        </button>
      </div>
    );
  }

  return (
    <div className={styles.page}>
      <ConsoleSidebar
        activeTab={activeTab}
        onTabChange={setActiveTab}
        journeys={journeys}
        selectedJourneyId={selectedJourneyId}
        onSelectJourney={handleSelectJourney}
        selectedChatId={selectedChatId}
        onSelectChat={handleSelectChat}
        selectedTaskId={selectedTaskId}
        onSelectTask={handleSelectTask}
        onArchiveTask={handleArchiveTask}
        chats={chats}
        tasks={activeTasks}
        onNewChat={handleNewChat}
        onDeleteChat={handleDeleteChat}
      />
      <main className={styles.main}>
        {activeTab === 'chat' ? (
          selectedJourneyId !== 'my_space' && chats.length === 0 ? (
            <div className={styles.empty_state_screen}>
              <NoChatsGraphic />
              <h2>No chats started yet</h2>
              <p>Ask Orbis AI anything about this journey or start a new chat by clicking <strong>New Chat</strong> in the sidebar.</p>
            </div>
          ) : (
            <ConsoleWorkspace selectedChat={selectedChat} onSendMessage={handleSendMessage} isStreaming={isStreaming} isLoadingContent={isContentLoading} />
          )
        ) : selectedJourneyId !== 'my_space' && activeTasks.length === 0 ? (
          <div className={styles.empty_state_screen}>
            <AllTasksCompletedGraphic />
            <h2>All tasks completed!</h2>
            <p>Great! All your tasks for this journey are completed, nothing is pending.</p>
          </div>
        ) : selectedTask ? (
          <JourneyWorkspace selectedTask={selectedTask} onSendMessage={handleSendMessage} isStreaming={isStreaming} isLoadingContent={isContentLoading} />
        ) : (
          <ConsoleWorkspace selectedChat={undefined} onSendMessage={handleSendMessage} isStreaming={isStreaming} isLoadingContent={isContentLoading} />
        )}
      </main>
    </div>
  );
};

export default ConsolePage;

