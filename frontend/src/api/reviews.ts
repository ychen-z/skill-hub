import request from './request'

// 获取评价列表 - public
export const getReviews = (skillId: number) => request.get(`/v1/skills/${skillId}/reviews`)

// 提交/修改评价 - auth
export const submitReview = (skillId: number, data: { rating: number; comment?: string }) =>
  request.post(`/v1/skills/${skillId}/reviews`, data)
