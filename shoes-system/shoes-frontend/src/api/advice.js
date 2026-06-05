import request from '@/utils/request'

export const adviceApi = {
  getPlanById(planId) {
    return request({
      url: `/advice/plan/${planId}`,
      method: 'get'
    })
  },
}
