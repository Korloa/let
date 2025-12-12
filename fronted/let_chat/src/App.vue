<script setup>
import { useChatStore } from './stores/chatStore';
import SidebarLeft from './components/SidebarLeft.vue';
import Main from './components/Main.vue';
import SidebarRight from './components/SidebarRight.vue';

const chatStore = useChatStore();
</script>

<template>
  <div class="flex h-screen w-screen overflow-hidden">
    <div class="w-64 flex-shrink-0 border-r border-gray-700">
      <SidebarLeft />
    </div>
    <div class="flex-1 flex flex-col relative transition-all duration-300">
      <Main />
    </div>
    <div class="w-[45%] flex-shrink-0 border-l border-gray-700 bg-gray-800 transition-all duration-300 shadow-xl z-10">
      <SidebarRight />
    </div>
  </div>
</template>

<style>
</style>