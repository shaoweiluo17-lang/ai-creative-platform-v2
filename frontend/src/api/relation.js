import request from './request'

export const listRelations = (sourceType, sourceId) => request.get(`/relations/${sourceType}/${sourceId}`)
export const bindRelation = (data) => request.post('/relations', data)
export const unbindRelation = (sourceType, sourceId, targetType, targetId) =>
  request.delete(`/relations/${sourceType}/${sourceId}`, { data: { target_type: targetType, target_id: targetId } })
