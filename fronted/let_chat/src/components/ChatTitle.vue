<!-- src/components/ChatTitle.vue -->
<script setup>
import { useChatStore } from '../stores/chatStore';
import { computed } from 'vue';
import ModelChoose from './ModelChoose.vue';
import { 
  Bars3Icon, 
  XMarkIcon, 
  CodeBracketIcon, 
  DocumentTextIcon, 
  PhotoIcon,
  ChatBubbleLeftIcon 
} from '@heroicons/vue/24/outline';

const chatStore = useChatStore();

// 根据当前模式显示不同的标题
const title = computed(() => {
  switch(chatStore.appMode) {
    case 'picture':
      return '图片对话';
    case 'word':
      return '文档对话';
    case 'code':
      return '代码对话';
    case 'none':
    default:
      return '新对话';
  }
});

// 根据模式显示不同的描述
const description = computed(() => {
  switch(chatStore.appMode) {
    case 'picture':
      return '上传图片并开始对话';
    case 'word':
      return '编辑文档并进行讨论';
    case 'code':
      return '编写和调试代码';
    case 'none':
    default:
      return '请选择对话模式开始';
  }
});

// 切换左侧栏显示/隐藏
const toggleLeftBar = () => {
  chatStore.isLeftBarOpen = !chatStore.isLeftBarOpen;
};
</script>

<template>
  <div class="flex items-center justify-between px-3 py-2">
    <div>
        <ModelChoose />
    </div>
    <div>
        <span>{{ chatStore.chatTitle }}</span>
    </div>
    <div>
        <img class="w-8 h-8" src="../assets/rightBtn.png"></img>
    </div>
  </div>
</template>

<style scoped>
/* 添加一些平滑过渡效果 */
button {
  transition: background-color 0.2s ease;
}
</style>