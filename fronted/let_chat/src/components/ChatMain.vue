<!-- src/components/ChatMain.vue -->
<script setup>
import { useChatStore } from '../stores/chatStore';
import { computed, ref, watch, nextTick,onMounted } from 'vue';
import { 
  UserIcon, 
  Cog6ToothIcon, 
  CheckCircleIcon,
  ExclamationCircleIcon
} from '@heroicons/vue/24/outline';

const chatStore = useChatStore();
const messagesEndRef = ref(null);

// 模拟聊天消息（实际项目中应该从后端获取）
const messages = ref([
  { id: 1, text: '你好！我可以帮你处理图片、文档和代码。请选择一种模式开始。', sender: 'ai', timestamp: '10:00' },
  { id: 2, text: '我想上传一张图片处理', sender: 'user', timestamp: '10:01' },
]);

// 当前输入的消息
const currentMessage = ref('');

// 滚动到底部
const scrollToBottom = () => {
  nextTick(() => {
    messagesEndRef.value?.scrollIntoView({ behavior: 'smooth' });
  });
};

// 发送消息
const sendMessage = () => {
  if (!currentMessage.value.trim()) return;
  
  const newMessage = {
    id: messages.value.length + 1,
    text: currentMessage.value,
    sender: 'user',
    timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
  };
  
  messages.value.push(newMessage);
  currentMessage.value = '';
  
  // 模拟AI回复
  setTimeout(() => {
    const aiResponse = {
      id: messages.value.length + 1,
      text: '我收到了你的消息："' + newMessage.text + '"。这是一个示例回复。',
      sender: 'ai',
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };
    messages.value.push(aiResponse);
    scrollToBottom();
  }, 1000);
  
  scrollToBottom();
};

// 根据当前模式显示不同的提示
const modeHint = computed(() => {
  switch(chatStore.appMode) {
    case 'picture':
      return {
        title: '图片模式已启用',
        description: '你可以上传图片，我会帮你分析、描述或处理图片内容。',
        action: '点击这里上传图片或直接拖放',
        color: 'border-indigo-500 bg-indigo-500/10'
      };
    case 'word':
      return {
        title: '文档模式已启用',
        description: '我可以帮你编辑文档、检查语法或翻译文本。',
        action: '粘贴或输入你的文档内容',
        color: 'border-green-500 bg-green-500/10'
      };
    case 'code':
      return {
        title: '代码模式已启用',
        description: '我可以帮你编写、调试或解释代码。',
        action: '输入你的代码或上传代码文件',
        color: 'border-blue-500 bg-blue-500/10'
      };
    default:
      return {
        title: '请选择对话模式',
        description: '选择图片、文档或代码模式开始对话。',
        action: '点击上方的模式按钮进行选择',
        color: 'border-gray-500 bg-gray-500/10'
      };
  }
});

// 组件挂载时滚动到底部
onMounted(() => {
  scrollToBottom();
});

// 消息变化时滚动到底部
watch(messages, () => {
  scrollToBottom();
}, { deep: true });
</script>

<template>
  <div class="flex-1 overflow-y-auto p-4">
    <!-- 模式提示 -->
    <div v-if="chatStore.isNewChat" class="mb-6">
      <div :class="['rounded-xl border p-6 text-center transition-all duration-300 hover:scale-[1.02]', modeHint.color]">
        <div class="inline-flex items-center justify-center w-12 h-12 rounded-full bg-gray-800 mb-4">
          <Cog6ToothIcon class="w-6 h-6" />
        </div>
        <h3 class="text-xl font-semibold text-white mb-2">{{ modeHint.title }}</h3>
        <p class="text-gray-300 mb-4">{{ modeHint.description }}</p>
        <div class="inline-flex items-center space-x-2 text-sm text-gray-400 bg-gray-800/50 px-4 py-2 rounded-lg">
          <ExclamationCircleIcon class="w-4 h-4" />
          <span>{{ modeHint.action }}</span>
        </div>
      </div>
    </div>
    
    <!-- 消息列表 -->
    <div class="space-y-6 max-w-3xl mx-auto">
      <div
        v-for="message in messages"
        :key="message.id"
        :class="[
          'flex gap-4 p-4 rounded-2xl transition-all duration-200 hover:bg-gray-800/30',
          message.sender === 'user' ? 'flex-row-reverse' : ''
        ]"
      >
        <!-- 头像 -->
        <div :class="[
          'flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center',
          message.sender === 'user' 
            ? 'bg-indigo-600' 
            : 'bg-gray-700'
        ]">
          <UserIcon v-if="message.sender === 'user'" class="w-5 h-5 text-white" />
          <!-- <img v-else src="/api/placeholder/32/32" class="w-5 h-5" alt="AI" /> -->
        </div>
        
        <!-- 消息内容 -->
        <div :class="[
          'flex-1 max-w-[80%]',
          message.sender === 'user' ? 'text-right' : ''
        ]">
          <div :class="[
            'inline-block px-4 py-3 rounded-2xl text-sm',
            message.sender === 'user'
              ? 'bg-indigo-600 text-white rounded-br-none'
              : 'bg-gray-700 text-gray-100 rounded-bl-none'
          ]">
            <p class="whitespace-pre-wrap">{{ message.text }}</p>
          </div>
          
          <!-- 时间戳 -->
          <div class="mt-2 flex items-center space-x-2 text-xs text-gray-400"
               :class="message.sender === 'user' ? 'justify-end' : ''">
            <span>{{ message.timestamp }}</span>
            <CheckCircleIcon v-if="message.sender === 'user'" class="w-3 h-3 text-blue-400" />
          </div>
        </div>
      </div>
    </div>
    
    <!-- 空消息提示 -->
    <div v-if="messages.length === 0 && !chatStore.isNewChat" class="flex flex-col items-center justify-center h-full text-gray-500">
      <div class="w-16 h-16 mb-4 rounded-full bg-gray-800 flex items-center justify-center">
        <ChatBubbleLeftIcon class="w-8 h-8" />
      </div>
      <h3 class="text-lg font-medium mb-2">没有消息</h3>
      <p>开始对话吧！</p>
    </div>
    
    <!-- 用于自动滚动的元素 -->
    <div ref="messagesEndRef" />
  </div>
</template>

<style scoped>
/* 自定义滚动条 */
::-webkit-scrollbar {
  width: 6px;
}

::-webkit-scrollbar-track {
  background: transparent;
}

::-webkit-scrollbar-thumb {
  background: #4b5563;
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: #6b7280;
}
</style>