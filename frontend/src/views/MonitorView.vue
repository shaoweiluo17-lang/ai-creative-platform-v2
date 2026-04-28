<template>
  <div class="page">
    <h2>模型调用监控</h2>

    <el-card class="mb16">
      <el-form :inline="true" :model="filters">
        <el-form-item label="模型">
          <el-input v-model="filters.model_name" placeholder="模型名称" style="width: 200px" />
        </el-form-item>
        <el-form-item label="Agent">
          <el-input v-model="filters.agent_id" placeholder="agent id" style="width: 160px" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filters.status" style="width: 120px">
            <el-option label="全部" value="" />
            <el-option label="成功" value="success" />
            <el-option label="失败" value="failed" />
          </el-select>
        </el-form-item>
        <el-form-item label="时间">
          <el-select v-model="filters.hours" style="width: 110px">
            <el-option label="1小时" :value="1" />
            <el-option label="6小时" :value="6" />
            <el-option label="24小时" :value="24" />
            <el-option label="7天" :value="168" />
            <el-option label="30天" :value="720" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="search">查询</el-button>
          <el-button @click="reset">重置</el-button>
          <el-button type="success" @click="exportCsv">导出CSV</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-row :gutter="12" class="mb16">
      <el-col :span="6"><el-card>总调用：{{ overview.total_calls || 0 }}</el-card></el-col>
      <el-col :span="6"><el-card>成功率：{{ overview.success_rate || 0 }}%</el-card></el-col>
      <el-col :span="6"><el-card>平均耗时：{{ overview.avg_latency_ms || 0 }}ms</el-card></el-col>
      <el-col :span="6"><el-card>失败数：{{ overview.failed_calls || 0 }}</el-card></el-col>
    </el-row>

    <el-row :gutter="12" class="mb16">
      <el-col :span="24">
        <el-card>
          <template #header>调用趋势 + 耗时趋势（分钟）</template>
          <el-table :data="trends.points || []" size="small" max-height="300">
            <el-table-column prop="time" label="时间" min-width="160" />
            <el-table-column prop="total_calls" label="调用量" width="100" />
            <el-table-column prop="avg_latency_ms" label="平均耗时(ms)" width="130" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-card>
      <template #header>调用明细</template>
      <el-table :data="logs.items || []" border size="small">
        <el-table-column prop="request_id" label="Request ID" min-width="180" />
        <el-table-column prop="model_name" label="模型" width="140" />
        <el-table-column prop="agent_id" label="Agent" width="90" />
        <el-table-column prop="status" label="状态" width="70" />
        <el-table-column prop="latency_ms" label="耗时(ms)" width="90" />
        <el-table-column prop="total_tokens" label="Tokens" width="80" />
        <el-table-column prop="start_time" label="时间" min-width="160" />
      </el-table>
      <div class="pager">
        <el-pagination
          background
          layout="total, sizes, prev, pager, next"
          :total="logs.total || 0"
          v-model:current-page="page.page"
          v-model:page-size="page.pageSize"
          :page-sizes="[20, 50, 100]"
          @change="loadLogs"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { getMonitorOverview, getMonitorLogs, getMonitorTrends, getMonitorExportUrl } from '@/api/monitor'

const overview = reactive({})
const logs = reactive({ items: [], total: 0 })
const trends = reactive({ points: [] })
const page = reactive({ page: 1, pageSize: 20 })
const filters = reactive({ model_name: '', agent_id: '', status: '', hours: 24 })

const buildParams = () => ({
  hours: filters.hours,
  model_name: filters.model_name || undefined,
  agent_id: filters.agent_id || undefined,
  status: filters.status || undefined,
  page: page.page,
  page_size: page.pageSize,
})

const loadOverview = async () => {
  const { data } = await getMonitorOverview(buildParams())
  Object.assign(overview, data)
}

const loadTrends = async () => {
  const { data } = await getMonitorTrends({ hours: filters.hours, model_name: filters.model_name || undefined })
  trends.points = data.points || []
}

const loadLogs = async () => {
  const { data } = await getMonitorLogs(buildParams())
  logs.items = data.items || []
  logs.total = data.total || 0
}

const search = async () => { page.page = 1; await Promise.all([loadOverview(), loadTrends(), loadLogs()]) }

const reset = async () => {
  filters.model_name = ''; filters.agent_id = ''; filters.status = ''; filters.hours = 24
  await search()
}

const exportCsv = () => {
  const p = buildParams(); delete p.page; delete p.page_size
  window.open(getMonitorExportUrl(p), '_blank')
  ElMessage.success('已开始导出')
}

onMounted(() => Promise.all([loadOverview(), loadTrends(), loadLogs()]))
</script>

<style scoped>
.page { display: flex; flex-direction: column; }
.mb16 { margin-bottom: 16px; }
.pager { margin-top: 12px; display: flex; justify-content: flex-end; }
</style>
