import request from './request'

export const getMonitorOverview = (params) => request.get('/monitor/overview', { params })
export const getMonitorTrends = (params) => request.get('/monitor/trends', { params })
export const getMonitorLogs = (params) => request.get('/monitor/logs', { params })
export const getMonitorExportUrl = (params = {}) => {
  const query = new URLSearchParams(params).toString()
  return `/api/v1/monitor/logs/export${query ? '?' + query : ''}`
}
