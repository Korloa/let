<!-- src/components/Main.vue -->
<script setup>
import { computed } from 'vue';
import { useChatStore } from '../stores/chatStore';
import ChatTitle from './ChatTitle.vue';
import ChatMain from './ChatMain.vue';
import ChatInput from './ChatInput.vue';

const chatStore = useChatStore();

// 根据聊天状态控制布局
const mainContainerClass = computed(() => ({
  'flex flex-col h-full': true,
  'transition-all duration-300': true,
  'opacity-50': chatStore.isRightBarOpen, // 右侧栏打开时主区域稍微变暗
}));
</script>

<template>
  <div :class="mainContainerClass">
    <!-- 聊天标题区域 -->
    <ChatTitle />
    
    <!-- 聊天消息主区域 -->
    <ChatMain />
    
    <!-- 聊天输入区域 -->
    <ChatInput />
  </div>
</template>