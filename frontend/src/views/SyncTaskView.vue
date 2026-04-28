<template>
  <div>
    <h2>同步任务</h2>
    <el-card class="mb16">
      <el-form :inline="true" :model="form">
        <el-form-item label="来源">
          <el-select v-model="form.source" style="width: 180px">
            <el-option label="QwenPaw" value="qwenpaw" />
            <el-option label="墨白" value="mo_bai" />
          </el-select>
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="form.sync_type" style="width: 150px">
            <el-option label="调用日志" value="call_log" />
            <el-option label="小说" value="novel" />
            <el-option label="全量" value="full" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="triggerSync">触发同步</el-button>
          <el-button @click="loadData">刷新</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card>
      <el-table :data="list.items || []" border>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="source" label="来源" width="100" />
        <el-table-column prop="sync_type" label="类型" width="100" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'success' ? 'success' : row.status === 'failed' ? 'danger' : 'warning'">
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="processed_count" label="处理数" width="90" />
        <el-table-column prop="success_count" label="成功" width="80" />
        <el-table-column prop="failed_count" label="失败" width="80" />
        <el-table-column prop="error_message" label="错误" min-width="150" show-overflow-tooltip />
        <el-table-column prop="created_at" label="创建时间" min-width="170" />
      </el-table>
      <div class="pager">
        <el-pagination
          background
          layout="total, sizes, prev, pager, next"
          :total="list.total || 0"
          v-model:current-page="page.page"
          v-model:page-size="page.pageSize"
          :page-sizes="[20, 50, 100]"
          @change="loadData"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { listSyncTasks, triggerSyncTask } from '@/api/sync'

const list = reactive({ items: [], total: 0 })
const page = reactive({ page: 1, pageSize: 20 })
const form = reactive({ source: 'qwenpaw', sync_type: 'call_log' })

const loadData = async () => {
  const { data } = await listSyncTasks({ page: page.page, page_size: page.pageSize })
  list.items = data.items || []
  list.total = data.total || 0
}

const triggerSync = async () => {
  await triggerSyncTask({ source: form.source, sync_type: form.sync_type })
  ElMessage.success('同步任务已触发，后台执行中')
  await loadData()
}

onMounted(loadData)
</script>

<style scoped>
.mb16 { margin-bottom: 16px; }
.pager { margin-top: 12px; display: flex; justify-content: flex-end; }
</style>
