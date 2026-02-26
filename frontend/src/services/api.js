import axios from 'axios'

const API_BASE_URL = '/api'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Chat API
export const chatAPI = {
  sendMessage: async (message, conversationId = null) => {
    const response = await api.post('/chat/message', {
      message,
      conversation_id: conversationId
    })
    return response.data
  },
  
  clearConversation: async () => {
    const response = await api.post('/chat/clear')
    return response.data
  },
  
  getTools: async () => {
    const response = await api.get('/chat/tools')
    return response.data
  }
}

// Customers API
export const customersAPI = {
  getAll: async (status = null) => {
    const params = status ? { status } : {}
    const response = await api.get('/customers/', { params })
    return response.data
  },
  
  get: async (id) => {
    const response = await api.get(`/customers/${id}`)
    return response.data
  },
  
  create: async (customer) => {
    const response = await api.post('/customers/', customer)
    return response.data
  },
  
  update: async (id, customer) => {
    const response = await api.put(`/customers/${id}`, customer)
    return response.data
  },
  
  delete: async (id) => {
    const response = await api.delete(`/customers/${id}`)
    return response.data
  },
  
  getNotes: async (customerId) => {
    const response = await api.get(`/customers/${customerId}/notes`)
    return response.data
  },
  
  addNote: async (customerId, note) => {
    const response = await api.post(`/customers/${customerId}/notes`, note)
    return response.data
  },
  
  getInteractions: async (customerId) => {
    const response = await api.get(`/customers/${customerId}/interactions`)
    return response.data
  },
  
  addInteraction: async (customerId, interaction) => {
    const response = await api.post(`/customers/${customerId}/interactions`, interaction)
    return response.data
  }
}

export default api
