import request from './request'

export const listSyncTasks = (params) => request.get('/sync/tasks', { params })
export const triggerSyncTask = (data) => request.post('/sync/trigger', data)
export const getSyncTask = (id) => request.get(`/sync/tasks/${id}`)
