<script setup>
import { ref, computed } from 'vue';
import { useChatStore } from '../stores/chatStore';

const store = useChatStore();
const searchQuery = ref('');

// 简单的搜索过滤逻辑
const filteredChats = computed(() => {
  return store.chatHistory.filter(chat => 
    chat.title.toLowerCase().includes(searchQuery.value.toLowerCase())
  );
});
</script>

<template>
  <div class="flex flex-col h-full p-4">
    <!-- 新建聊天按钮 -->
    <button class="w-full bg-blue-600 hover:bg-blue-500 text-white py-2 px-4 rounded-lg mb-4 flex items-center justify-center gap-2 transition">
      <span>+</span> 新对话
    </button>

    <!-- 搜索框 -->
    <div class="relative mb-4">
      <input 
        v-model="searchQuery" 
        type="text" 
        placeholder="搜索聊天记录..." 
        class="w-full bg-gray-800 border border-gray-700 rounded p-2 text-sm focus:outline-none focus:border-blue-500"
      />
    </div>

    <!-- 列表区域 -->
    <div class="flex-1 overflow-y-auto space-y-2">
      <div 
        v-for="chat in filteredChats" 
        :key="chat.id"
        class="p-3 rounded hover:bg-gray-800 cursor-pointer text-sm text-gray-300 transition"
      >
        <div class="font-medium text-white">{{ chat.title }}</div>
        <div class="text-xs text-gray-500 mt-1">{{ chat.date }}</div>
      </div>
    </div>
  </div>
</template>