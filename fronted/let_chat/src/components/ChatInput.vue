<!-- src/components/ChatInput.vue -->
<script setup>
import { useChatStore } from '../stores/chatStore';
import { ref, computed } from 'vue';
import { 
  PaperAirplaneIcon, 
  PaperClipIcon, 
  CodeBracketIcon,
  DocumentTextIcon,
  PhotoIcon,
  MicrophoneIcon,
  FaceSmileIcon,
  XMarkIcon
} from '@heroicons/vue/24/outline';

const chatStore = useChatStore();
const inputText = ref('');
const isRecording = ref(false);

// 根据当前模式显示不同的占位符
const placeholderText = computed(() => {
  switch(chatStore.appMode) {
    case 'picture':
      return '描述你想要对图片进行的操作...';
    case 'word':
      return '输入文档内容或问题...';
    case 'code':
      return '输入代码或描述你的编程问题...';
    case 'none':
    default:
      return '请先选择对话模式...';
  }
});

// 发送消息
const sendMessage = () => {
  if (!inputText.value.trim()) return;
  
  // 这里应该触发发送消息的逻辑
  console.log('发送消息:', inputText.value);
  
  // 清空输入框
  inputText.value = '';
};

// 处理键盘事件
const handleKeyDown = (event) => {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault();
    sendMessage();
  }
};

// 开始/停止录音
const toggleRecording = () => {
  isRecording.value = !isRecording.value;
  // 这里可以添加录音逻辑
};

// 上传文件
const handleFileUpload = (event) => {
  const file = event.target.files[0];
  if (!file) return;
  
  // 根据当前模式处理文件
  switch(chatStore.appMode) {
    case 'picture':
      if (file.type.startsWith('image/')) {
        console.log('上传图片:', file.name);
        // 这里可以调用store中的方法
        chatStore.pictureState.currentImage = file;
        chatStore.pictureState.imageList.push(file.name);
        chatStore.pictureState.imageCount++;
      }
      break;
    case 'word':
      if (file.type.includes('document') || file.name.endsWith('.txt')) {
        console.log('上传文档:', file.name);
        // 处理文档
      }
      break;
    case 'code':
      if (file.name.endsWith('.js') || file.name.endsWith('.py') || file.name.endsWith('.html')) {
        console.log('上传代码文件:', file.name);
        // 处理代码文件
      }
      break;
  }
  
  // 重置文件输入
  event.target.value = '';
};
</script>

<template>
  <div class="border-t border-gray-700 bg-gray-800/50 backdrop-blur-sm">
    <!-- 模式相关的操作按钮 -->
    <div v-if="chatStore.appMode !== 'none'" class="px-4 pt-3">
      <div class="flex items-center space-x-2 overflow-x-auto pb-2">
        <!-- 图片模式按钮 -->
        <template v-if="chatStore.appMode === 'picture'">
          <label class="flex items-center space-x-1 px-3 py-1.5 bg-gray-700 hover:bg-gray-600 rounded-lg cursor-pointer transition-colors">
            <PhotoIcon class="w-4 h-4" />
            <span class="text-sm">上传图片</span>
            <input type="file" accept="image/*" @change="handleFileUpload" class="hidden" />
          </label>
          <button class="flex items-center space-x-1 px-3 py-1.5 bg-gray-700 hover:bg-gray-600 rounded-lg transition-colors">
            <span class="text-sm">调整亮度</span>
          </button>
          <button class="flex items-center space-x-1 px-3 py-1.5 bg-gray-700 hover:bg-gray-600 rounded-lg transition-colors">
            <span class="text-sm">添加滤镜</span>
          </button>
        </template>
        
        <!-- 文档模式按钮 -->
        <template v-else-if="chatStore.appMode === 'word'">
          <label class="flex items-center space-x-1 px-3 py-1.5 bg-gray-700 hover:bg-gray-600 rounded-lg cursor-pointer transition-colors">
            <DocumentTextIcon class="w-4 h-4" />
            <span class="text-sm">上传文档</span>
            <input type="file" accept=".txt,.doc,.docx,.pdf" @change="handleFileUpload" class="hidden" />
          </label>
          <button class="flex items-center space-x-1 px-3 py-1.5 bg-gray-700 hover:bg-gray-600 rounded-lg transition-colors">
            <span class="text-sm">检查语法</span>
          </button>
          <button class="flex items-center space-x-1 px-3 py-1.5 bg-gray-700 hover:bg-gray-600 rounded-lg transition-colors">
            <span class="text-sm">翻译</span>
          </button>
        </template>
        
        <!-- 代码模式按钮 -->
        <template v-else-if="chatStore.appMode === 'code'">
          <label class="flex items-center space-x-1 px-3 py-1.5 bg-gray-700 hover:bg-gray-600 rounded-lg cursor-pointer transition-colors">
            <CodeBracketIcon class="w-4 h-4" />
            <span class="text-sm">上传代码</span>
            <input type="file" accept=".js,.py,.html,.css,.java" @change="handleFileUpload" class="hidden" />
          </label>
          <button class="flex items-center space-x-1 px-3 py-1.5 bg-gray-700 hover:bg-gray-600 rounded-lg transition-colors">
            <span class="text-sm">运行代码</span>
          </button>
          <button class="flex items-center space-x-1 px-3 py-1.5 bg-gray-700 hover:bg-gray-600 rounded-lg transition-colors">
            <span class="text-sm">调试</span>
          </button>
        </template>
      </div>
    </div>
    
    <!-- 输入区域 -->
    <div class="p-4">
      <div class="flex items-end space-x-3">
        <!-- 左侧附加按钮 -->
        <div class="flex items-center space-x-1">
          <label class="p-2 rounded-lg hover:bg-gray-700 cursor-pointer transition-colors" title="上传文件">
            <PaperClipIcon class="w-5 h-5 text-gray-400" />
            <input type="file" @change="handleFileUpload" class="hidden" />
          </label>
          <button 
            @click="toggleRecording"
            :class="[
              'p-2 rounded-lg transition-colors',
              isRecording 
                ? 'bg-red-500 hover:bg-red-600' 
                : 'hover:bg-gray-700'
            ]"
            :title="isRecording ? '停止录音' : '开始录音'"
          >
            <MicrophoneIcon class="w-5 h-5" :class="isRecording ? 'text-white' : 'text-gray-400'" />
          </button>
        </div>
        
        <!-- 文本输入框 -->
        <div class="flex-1 relative">
          <textarea
            v-model="inputText"
            @keydown="handleKeyDown"
            :placeholder="placeholderText"
            :disabled="chatStore.appMode === 'none'"
            rows="1"
            class="w-full px-4 py-3 bg-gray-700 border border-gray-600 rounded-xl text-white placeholder-gray-400 resize-none focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent disabled:opacity-50 disabled:cursor-not-allowed"
            style="min-height: 44px; max-height: 120px;"
            @input="autoResize"
            ref="textAreaRef"
          />
          
          <!-- 表情按钮 -->
          <button class="absolute right-2 bottom-2 p-1 hover:bg-gray-600 rounded transition-colors">
            <FaceSmileIcon class="w-5 h-5 text-gray-400" />
          </button>
        </div>
        
        <!-- 发送按钮 -->
        <button
          @click="sendMessage"
          :disabled="!inputText.trim() || chatStore.appMode === 'none'"
          :class="[
            'p-3 rounded-xl transition-all duration-200',
            inputText.trim() && chatStore.appMode !== 'none'
              ? 'bg-indigo-600 hover:bg-indigo-700 text-white'
              : 'bg-gray-700 text-gray-400 cursor-not-allowed'
          ]"
          title="发送消息"
        >
          <PaperAirplaneIcon class="w-5 h-5" />
        </button>
      </div>
      
      <!-- 输入提示 -->
      <div class="mt-2 text-xs text-gray-500 text-center">
        按 Enter 发送，Shift + Enter 换行
        <span v-if="chatStore.appMode !== 'none'" class="ml-2">
          • 当前模式: 
          <span :class="{
            'text-indigo-400': chatStore.appMode === 'picture',
            'text-green-400': chatStore.appMode === 'word',
            'text-blue-400': chatStore.appMode === 'code'
          }">
            {{ 
              chatStore.appMode === 'picture' ? '图片' : 
              chatStore.appMode === 'word' ? '文档' : 
              chatStore.appMode === 'code' ? '代码' : ''
            }}模式
          </span>
        </span>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  methods: {
    autoResize(event) {
      const textarea = event.target;
      textarea.style.height = 'auto';
      textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px';
    }
  }
}
</script>

<style scoped>
/* 自定义滚动条 */
textarea::-webkit-scrollbar {
  width: 4px;
}

textarea::-webkit-scrollbar-track {
  background: transparent;
}

textarea::-webkit-scrollbar-thumb {
  background: #4b5563;
  border-radius: 2px;
}
</style>