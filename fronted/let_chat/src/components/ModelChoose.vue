<!-- src/components/ModelChoose.vue -->
<script setup>
import { useChatStore } from '../stores/chatStore';
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { 
  ChevronDownIcon,
  ChevronUpIcon,
  CodeBracketIcon,
  EyeIcon,
  CubeIcon,
  LockClosedIcon,
  DocumentTextIcon,
  CheckIcon
} from '@heroicons/vue/24/outline';

const chatStore = useChatStore();
const isDropdownOpen = ref(false);
const dropdownRef = ref(null);

// 获取当前选中的模型
const currentModel = computed(() => chatStore.selectedModel);

// 根据模型类型获取图标
const getModelIcon = (modelType, iconType) => {
  switch (iconType || modelType) {
    case 'code':
    case 'code-icon':
      return CodeBracketIcon;
    case 'vision':
    case 'vision-icon':
      return EyeIcon;
    case 'multimodal':
    case 'multimodal-icon':
      return CubeIcon;
    case 'encrypted':
    case 'encrypted-icon':
      return LockClosedIcon;
    case 'text':
    case 'text-icon':
    default:
      return DocumentTextIcon;
  }
};

// 切换下拉菜单显示/隐藏
const toggleDropdown = () => {
  isDropdownOpen.value = !isDropdownOpen.value;
};

// 选择模型
const handleSelectModel = (modelId) => {
  chatStore.selectModel(modelId);
  isDropdownOpen.value = false;
};

// 点击外部关闭下拉菜单
const handleClickOutside = (event) => {
  if (dropdownRef.value && !dropdownRef.value.contains(event.target)) {
    isDropdownOpen.value = false;
  }
};

// 监听点击外部事件
onMounted(() => {
  document.addEventListener('click', handleClickOutside);
});

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside);
});

// 模型类型描述
const getTypeDescription = (type) => {
  const descriptions = {
    'text': '文本模型',
    'vision': '视觉模型',
    'multimodal': '多模态模型',
    'encrypted': '加密模型',
    'code': '代码模型'
  };
  return descriptions[type] || '通用模型';
};
</script>

<template>
  <div class="relative" ref="dropdownRef">
    <!-- 模型选择器按钮 -->
    <button
      @click="toggleDropdown"
      class="flex items-center justify-between px-3 py-2 text-sm font-medium text-gray-200 bg-gray-800 border border-gray-700 rounded-lg hover:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-opacity-50 transition-all duration-200 min-w-[180px]"
      :class="{ 'ring-2 ring-blue-500 ring-opacity-50': isDropdownOpen }"
    >
      <div class="flex items-center space-x-2">
        <!-- 模型图标 -->
        <component 
          :is="getModelIcon(currentModel.type, currentModel.icon)" 
          class="w-4 h-4 text-blue-400"
        />
        <span class="truncate">{{ currentModel.name }}</span>
      </div>
      <div class="ml-2">
        <ChevronDownIcon 
          v-if="!isDropdownOpen" 
          class="w-4 h-4 text-gray-400 transition-transform duration-200"
        />
        <ChevronUpIcon 
          v-else 
          class="w-4 h-4 text-gray-400 transition-transform duration-200"
        />
      </div>
    </button>

    <!-- 下拉菜单 -->
    <div
      v-show="isDropdownOpen"
      class="absolute top-full left-0 mt-1 w-64 bg-gray-800 border border-gray-700 rounded-lg shadow-lg z-50 overflow-hidden animate-fade-in"
    >
      <div class="py-1">
        <!-- 菜单标题 -->
        <div class="px-4 py-2 text-xs font-semibold text-gray-400 uppercase tracking-wider border-b border-gray-700">
          选择模型
        </div>
        
        <!-- 模型列表 -->
        <ul class="max-h-60 overflow-y-auto">
          <li
            v-for="model in chatStore.modelList"
            :key="model.id"
            class="px-4 py-3 hover:bg-gray-700/50 cursor-pointer transition-colors duration-150 border-b border-gray-700/50 last:border-b-0"
            :class="{ 
              'bg-blue-500/10 border-l-2 border-l-blue-500': model.selected 
            }"
            @click="handleSelectModel(model.id)"
          >
            <div class="flex items-start">
              <!-- 左侧图标和内容 -->
              <div class="flex-1 min-w-0">
                <div class="flex items-center space-x-2">
                  <!-- 模型类型图标 -->
                  <div class="flex-shrink-0 w-8 h-8 rounded-md bg-gray-700 flex items-center justify-center">
                    <component 
                      :is="getModelIcon(model.type, model.icon)" 
                      class="w-4 h-4"
                      :class="{
                        'text-blue-400': model.type === 'text',
                        'text-green-400': model.type === 'vision',
                        'text-purple-400': model.type === 'multimodal',
                        'text-yellow-400': model.type === 'encrypted',
                        'text-cyan-400': model.type === 'code',
                      }"
                    />
                  </div>
                  
                  <div class="flex-1 min-w-0">
                    <div class="flex items-center justify-between">
                      <span class="font-medium text-gray-100 truncate">
                        {{ model.name }}
                      </span>
                      <span 
                        v-if="model.selected"
                        class="ml-2 flex-shrink-0"
                      >
                        <CheckIcon class="w-4 h-4 text-blue-400" />
                      </span>
                    </div>
                    
                    <!-- 模型描述 -->
                    <p class="mt-1 text-xs text-gray-400 line-clamp-2">
                      {{ model.description }}
                    </p>
                    
                    <!-- 模型标签 -->
                    <div class="mt-2 flex items-center space-x-2">
                      <span 
                        class="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium"
                        :class="{
                          'bg-blue-500/20 text-blue-300': model.type === 'text',
                          'bg-green-500/20 text-green-300': model.type === 'vision',
                          'bg-purple-500/20 text-purple-300': model.type === 'multimodal',
                          'bg-yellow-500/20 text-yellow-300': model.type === 'encrypted',
                          'bg-cyan-500/20 text-cyan-300': model.type === 'code',
                        }"
                      >
                        {{ getTypeDescription(model.type) }}
                      </span>
                      
                      <!-- 特殊图标标签 -->
                      <span v-if="model.type === 'multimodal'" class="inline-flex items-center text-xs text-gray-400">
                        <EyeIcon class="w-3 h-3 mr-1" />
                        多模态
                      </span>
                      
                      <span v-if="model.type === 'encrypted'" class="inline-flex items-center text-xs text-gray-400">
                        <LockClosedIcon class="w-3 h-3 mr-1" />
                        加密
                      </span>
                    </div>
                  </div>
                </div>
              </div>
              
              <!-- 选中指示器 -->
              <div 
                v-if="model.selected"
                class="flex-shrink-0 ml-2 flex items-center justify-center w-5 h-5"
              >
                <div class="w-2 h-2 rounded-full bg-blue-500"></div>
              </div>
            </div>
          </li>
        </ul>
        
        <!-- 底部信息 -->
        <div class="px-4 py-3 bg-gray-900/50 border-t border-gray-700">
          <div class="text-xs text-gray-400">
            <div class="flex items-center justify-between">
              <span>当前模型</span>
              <span class="font-medium text-gray-300">{{ currentModel.name }}</span>
            </div>
            <div class="mt-1 text-gray-500">
              切换模型将重置当前对话
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
/* 下拉菜单动画 */
@keyframes fade-in {
  from {
    opacity: 0;
    transform: translateY(-8px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.animate-fade-in {
  animation: fade-in 0.2s ease-out;
}

/* 滚动条样式 */
ul::-webkit-scrollbar {
  width: 6px;
}

ul::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 3px;
}

ul::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 3px;
}

ul::-webkit-scrollbar-thumb:hover {
  background: rgba(255, 255, 255, 0.2);
}

/* 限制文本行数 */
.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>