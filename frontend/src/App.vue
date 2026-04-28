<template>
  <div class="layout">
    <aside class="sidebar">
      <h2>AI Platform</h2>
      <router-link to="/monitor">模型监控</router-link>
      <router-link to="/novels">小说管理</router-link>
      <router-link to="/sync-tasks">同步任务</router-link>
    </aside>
    <main class="main">
      <router-view />
    </main>
  </div>
</template>

<script setup>
</script>
