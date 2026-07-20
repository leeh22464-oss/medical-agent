<template>
  <div class="h-screen flex bg-gray-50">
    <!-- 侧边栏 -->
    <aside class="w-64 bg-white border-r border-gray-200 flex flex-col">
      <div class="p-4 border-b border-gray-200">
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 bg-blue-500 rounded-xl flex items-center justify-center">
            <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z"/>
            </svg>
          </div>
          <div>
            <h1 class="font-bold text-gray-800">医疗 Agent</h1>
            <p class="text-xs text-gray-500">智能健康咨询</p>
          </div>
        </div>
      </div>

      <div class="p-4">
        <el-button type="primary" class="w-full" @click="startNewChat">
          <svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/>
          </svg>
          新建对话
        </el-button>
      </div>

      <!-- 咨询类型选择 -->
      <div class="px-4 mb-4">
        <el-select v-model="selectedType" placeholder="选择咨询类型" class="w-full" @change="onTypeChange">
          <el-option v-for="t in types" :key="t.value" :label="t.label" :value="t.value">
            <div class="flex items-center gap-2">
              <span>{{ t.icon }}</span>
              <span>{{ t.label }}</span>
            </div>
          </el-option>
        </el-select>
      </div>

      <!-- 对话历史 -->
      <div class="flex-1 overflow-y-auto px-2">
        <div class="text-xs text-gray-500 px-2 py-1">历史对话</div>
        <div v-for="conv in chatStore.conversations" :key="conv.id" 
             class="p-2 rounded-lg cursor-pointer mb-1 hover:bg-gray-100 transition"
             :class="{ 'bg-blue-50': chatStore.currentConversation?.id === conv.id }"
             @click="selectConversation(conv.id)">
          <div class="text-sm text-gray-700 truncate">{{ conv.title || '新对话' }}</div>
          <div class="text-xs text-gray-400">{{ formatTime(conv.updated_at) }}</div>
        </div>
      </div>

      <!-- 底部用户信息 -->
      <div class="p-4 border-t border-gray-200">
        <div class="flex items-center justify-between">
          <div class="flex items-center gap-2">
            <div class="w-8 h-8 bg-gray-200 rounded-full flex items-center justify-center text-sm">
              {{ authStore.user?.username?.[0]?.toUpperCase() }}
            </div>
            <span class="text-sm text-gray-700">{{ authStore.user?.username }}</span>
          </div>
          <el-dropdown trigger="click">
            <span class="cursor-pointer p-1"><svg class="w-5 h-5 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 5v.01M12 12v.01M12 19v.01M12 6a1 1 0 110-2 1 1 0 010 2zm0 7a1 1 0 110-2 1 1 0 010 2zm0 7a1 1 0 110-2 1 1 0 010 2z"/></svg></span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="$router.push('/profile')">健康档案</el-dropdown-item>
                <el-dropdown-item divided @click="handleLogout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
    </aside>

    <!-- 主聊天区域 -->
    <main class="flex-1 flex flex-col">
      <!-- 聊天头部 -->
      <header class="h-14 bg-white border-b border-gray-200 px-6 flex items-center justify-between">
        <div>
          <h2 class="font-medium text-gray-800">{{ currentTitle }}</h2>
          <span class="text-xs text-gray-500">{{ currentTypeLabel }}</span>
        </div>
        <div class="flex gap-2">
          <el-button text @click="clearChat">清空</el-button>
        </div>
      </header>

      <!-- 消息区域 -->
      <div ref="messagesRef" class="flex-1 overflow-y-auto p-6 space-y-4">
        <!-- 欢迎消息 -->
        <div v-if="!chatStore.currentConversation?.messages?.length" class="flex items-center justify-center h-full">
          <div class="text-center max-w-md">
            <div class="w-20 h-20 bg-blue-100 rounded-2xl flex items-center justify-center mx-auto mb-4">
              <svg class="w-12 h-12 text-blue-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"/>
              </svg>
            </div>
            <h3 class="text-xl font-medium text-gray-800 mb-2">您好，我是医疗健康 Agent</h3>
            <p class="text-gray-500 mb-6">请描述您的症状或问题，我将为您提供专业的健康咨询。</p>
            <div class="grid grid-cols-2 gap-2">
              <button v-for="s in suggestions" :key="s" class="p-3 text-left text-sm bg-gray-50 rounded-lg hover:bg-gray-100 transition" @click="sendSuggestion(s)">
                {{ s }}
              </button>
            </div>
          </div>
        </div>

        <!-- 消息列表 -->
        <div v-for="(msg, idx) in chatStore.currentConversation?.messages" :key="idx" 
             :class="msg.role === 'user' ? 'flex justify-end' : 'flex justify-start'">
          <div :class="['max-w-2xl rounded-2xl px-4 py-3', msg.role === 'user' ? 'bg-blue-500 text-white' : 'bg-white border border-gray-200 text-gray-800']">
            <div class="message-content text-sm" v-html="renderMarkdown(msg.content)"></div>
            <div v-if="msg.role === 'assistant'" class="mt-2 pt-2 border-t border-gray-100 text-xs text-gray-400">
              <span v-if="msg.consultation_type">{{ getTypeLabel(msg.consultation_type) }}</span>
              <span v-if="msg.sources?.length"> · 引用 {{ msg.sources.length }} 篇资料</span>
            </div>
          </div>
        </div>

        <!-- 加载指示器 -->
        <div v-if="chatStore.isStreaming" class="flex justify-start">
          <div class="bg-white border border-gray-200 rounded-2xl px-4 py-3">
            <div class="flex items-center gap-2">
              <div class="w-2 h-2 bg-blue-500 rounded-full animate-bounce"></div>
              <div class="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style="animation-delay: 0.1s"></div>
              <div class="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style="animation-delay: 0.2s"></div>
            </div>
          </div>
        </div>
      </div>

      <!-- 输入区域 -->
      <footer class="bg-white border-t border-gray-200 p-4">
        <div class="flex gap-3 max-w-4xl mx-auto">
          <el-input v-model="inputMessage" placeholder="输入您的问题..." size="large" class="flex-1" 
                    @keyup.enter="sendMessage" :disabled="chatStore.isStreaming"/>
          <el-button type="primary" size="large" @click="sendMessage" :disabled="!inputMessage.trim() || chatStore.isStreaming">
            <svg v-if="!chatStore.isStreaming" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8"/>
            </svg>
            <span v-else>发送中...</span>
          </el-button>
        </div>
        <p class="text-xs text-gray-400 text-center mt-2">AI 辅助诊断，仅供参考，如有不适请及时就医</p>
      </footer>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useChatStore } from '@/stores/chat'
import { marked } from 'marked'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const authStore = useAuthStore()
const chatStore = useChatStore()

const inputMessage = ref('')
const messagesRef = ref()
const selectedType = ref('knowledge')

const types = [
  { value: 'symptom', label: '症状分析', icon: '🩺' },
  { value: 'drug', label: '用药咨询', icon: '💊' },
  { value: 'report', label: '报告解读', icon: '📋' },
  { value: 'lifestyle', label: '健康生活', icon: '🌿' },
  { value: 'knowledge', label: '知识问答', icon: '📚' },
]

const suggestions = [
  '最近总是头疼，应该怎么办？',
  '布洛芬的正确用法用量？',
  '帮我解读一下体检报告',
  '如何改善睡眠质量？',
]

const currentTitle = computed(() => chatStore.currentConversation?.title || '新对话')
const currentTypeLabel = computed(() => {
  const t = chatStore.currentConversation?.consultation_type || selectedType.value
  return types.find(x => x.value === t)?.label || '知识问答'
})

function getTypeLabel(type: string) {
  return types.find(x => x.value === type)?.label || type
}

function renderMarkdown(text: string) {
  return marked.parse(text || '', { async: false }) as string
}

function formatTime(dateStr?: string) {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  return d.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}

async function startNewChat() {
  await chatStore.createConversation({ consultation_type: selectedType.value, title: '新对话' })
  chatStore.currentConversation = chatStore.conversations[0]
}

function onTypeChange(val: string) {
  if (chatStore.currentConversation) {
    chatStore.currentConversation.consultation_type = val
  }
}

async function selectConversation(id: number) {
  const conv = await chatStore.fetchConversation(id)
  chatStore.currentConversation = conv
}

async function sendMessage() {
  if (!inputMessage.value.trim() || chatStore.isStreaming) return
  const msg = inputMessage.value.trim()
  inputMessage.value = ''
  await chatStore.sendMessage(msg, chatStore.currentConversation?.id)
  scrollToBottom()
}

function sendSuggestion(s: string) {
  inputMessage.value = s
  sendMessage()
}

async function clearChat() {
  if (chatStore.currentConversation?.messages?.length) {
    await ElMessageBox.confirm('确定要清空当前对话吗？', '提示', { type: 'warning' })
    chatStore.currentConversation.messages = []
  }
}

function scrollToBottom() {
  nextTick(() => {
    if (messagesRef.value) {
      messagesRef.value.scrollTop = messagesRef.value.scrollHeight
    }
  })
}

function handleLogout() {
  authStore.logout()
  router.push('/login')
  ElMessage.success('已退出登录')
}

watch(() => chatStore.currentConversation?.messages?.length, () => scrollToBottom())

onMounted(async () => {
  if (!authStore.isAuthenticated) {
    await authStore.fetchCurrentUser()
  }
  await chatStore.fetchConversations()
  if (chatStore.conversations.length > 0) {
    await selectConversation(chatStore.conversations[0].id)
  }
})
</script>
