import request from './request'

export const getCategories = () => request.get('/v1/categories')
