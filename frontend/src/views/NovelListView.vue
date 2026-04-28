<template>
  <div>
    <h2>小说管理</h2>
    <el-card class="mb16">
      <el-form :inline="true" :model="filters">
        <el-form-item label="关键词">
          <el-input v-model="filters.keyword" placeholder="书名关键字" style="width: 220px" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filters.status" style="width: 150px" clearable>
            <el-option label="草稿" value="draft" />
            <el-option label="连载中" value="serializing" />
            <el-option label="已完结" value="completed" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="search">查询</el-button>
          <el-button @click="reset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card>
      <el-table :data="list.items || []" border @row-click="goDetail" style="cursor: pointer">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="title" label="书名" min-width="220" />
        <el-table-column prop="source" label="来源" width="120" />
        <el-table-column prop="status" label="状态" width="120">
          <template #default="{ row }">
            <el-tag :type="row.status === 'completed' ? 'success' : ''">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="updated_at" label="更新时间" min-width="180" />
      </el-table>
      <div class="pager">
        <el-pagination background layout="total, sizes, prev, pager, next" :total="list.total || 0"
          v-model:current-page="page.page" v-model:page-size="page.pageSize" :page-sizes="[20, 50, 100]" @change="loadData" />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { listNovels } from '@/api/novel'

const router = useRouter()
const list = reactive({ items: [], total: 0 })
const page = reactive({ page: 1, pageSize: 20 })
const filters = reactive({ keyword: '', status: '' })

const loadData = async () => {
  const { data } = await listNovels({ page: page.page, page_size: page.pageSize, keyword: filters.keyword || undefined, status: filters.status || undefined })
  list.items = data.items || []
  list.total = data.total || 0
}
const search = async () => { page.page = 1; await loadData() }
const reset = async () => { filters.keyword = ''; filters.status = ''; await search() }
const goDetail = (row) => router.push(`/novels/${row.id}`)
onMounted(loadData)
</script>

<style scoped>
.mb16 { margin-bottom: 16px; }
.pager { margin-top: 12px; display: flex; justify-content: flex-end; }
</style>
