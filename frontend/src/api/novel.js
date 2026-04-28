import request from './request'

export const listNovels = (params) => request.get('/novels', { params })
export const getNovel = (id) => request.get(`/novels/${id}`)
export const createNovel = (data) => request.post('/novels', data)
export const updateNovel = (id, data) => request.put(`/novels/${id}`, data)

export const listChapters = (novelId) => request.get(`/novels/${novelId}/chapters`)
export const createChapter = (novelId, data) => request.post(`/novels/${novelId}/chapters`, data)
export const updateChapter = (novelId, chapterId, data) => request.put(`/novels/${novelId}/chapters/${chapterId}`, data)
export const deleteChapter = (novelId, chapterId) => request.delete(`/novels/${novelId}/chapters/${chapterId}`)

export const getOutline = (novelId) => request.get(`/novels/${novelId}/outline`)
export const saveOutline = (novelId, data) => request.put(`/novels/${novelId}/outline`, data)

export const listChapterVersions = (novelId, chapterId) => request.get(`/novels/${novelId}/chapters/${chapterId}/versions`)
export const rollbackChapterVersion = (novelId, chapterId, versionId) =>
  request.post(`/novels/${novelId}/chapters/${chapterId}/rollback/${versionId}`)
