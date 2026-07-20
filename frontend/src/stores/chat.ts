import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/api'

export interface Message {
  id?: number
  role: 'user' | 'assistant'
  content: string
  consultation_type?: string
  sources?: any[]
  created_at?: string
}

export interface Conversation {
  id: number
  title: string
  consultation_type: string
  is_active: boolean
  created_at: string
  messages: Message[]
}

export const useChatStore = defineStore('chat', () => {
  const conversations = ref<Conversation[]>([])
  const currentConversation = ref<Conversation | null>(null)
  const isLoading = ref(false)
  const isStreaming = ref(false)

  async function fetchConversations() {
    const res = await api.get('/api/chat/conversations')
    conversations.value = res.data
  }

  async function fetchConversation(id: number) {
    const res = await api.get(`/api/chat/conversations/${id}`)
    currentConversation.value = res.data
    return res.data
  }

  async function createConversation(data: { title?: string; consultation_type: string }) {
    const res = await api.post('/api/chat/conversations', data)
    conversations.value.unshift(res.data)
    return res.data
  }

  async function deleteConversation(id: number) {
    await api.delete(`/api/chat/conversations/${id}`)
    conversations.value = conversations.value.filter(c => c.id !== id)
    if (currentConversation.value?.id === id) {
      currentConversation.value = null
    }
  }

  async function sendMessage(message: string, conversationId?: number) {
    isStreaming.value = true
    const consultationType = currentConversation.value?.consultation_type || 'knowledge'
    
    // 添加用户消息
    const userMsg: Message = { role: 'user', content: message, consultation_type: consultationType }
    if (currentConversation.value) {
      if (!currentConversation.value.messages) currentConversation.value.messages = []
      currentConversation.value.messages.push(userMsg)
    }

    try {
      const response = await fetch('/api/chat/stream', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: JSON.stringify({ message, conversation_id: conversationId })
      })

      const reader = response.body?.getReader()
      const decoder = new TextDecoder()
      let fullContent = ''

      // 创建助手消息
      const assistantMsg: Message = { role: 'assistant', content: '', consultation_type: consultationType }
      if (currentConversation.value) {
        if (!currentConversation.value.messages) currentConversation.value.messages = []
        currentConversation.value.messages.push(assistantMsg)
      }

      while (reader) {
        const { done, value } = await reader.read()
        if (done) break

        const chunk = decoder.decode(value)
        const lines = chunk.split('\n')

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6))
              if (data.type === 'chunk' && data.content) {
                fullContent += data.content
                assistantMsg.content = fullContent
              } else if (data.type === 'done' && data.conversation_id) {
                currentConversation.value!.id = data.conversation_id
              }
            } catch {}
          }
        }
      }
    } finally {
      isStreaming.value = false
    }
  }

  return {
    conversations,
    currentConversation,
    isLoading,
    isStreaming,
    fetchConversations,
    fetchConversation,
    createConversation,
    deleteConversation,
    sendMessage
  }
})
