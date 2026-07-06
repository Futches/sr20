import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || '/api/v1';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Q&A Service
export const qaService = {
  askQuestion: async (question, conversationHistory = null) => {
    const response = await api.post('/qa/ask', {
      question,
      conversation_history: conversationHistory,
      n_context_docs: 5
    });
    return response.data;
  },

  suggestNextLesson: async (currentProgress) => {
    const response = await api.post('/qa/next-lesson', {
      current_progress: currentProgress
    });
    return response.data;
  },

  searchDocuments: async (query, nResults = 10) => {
    const response = await api.get('/qa/search', {
      params: { query, n_results: nResults }
    });
    return response.data;
  }
};

// Document Service
export const documentService = {
  upload: async (file, documentType, description = null) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('document_type', documentType);
    if (description) {
      formData.append('description', description);
    }

    const response = await api.post('/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  list: async (documentType = null) => {
    const params = documentType ? { document_type: documentType } : {};
    const response = await api.get('/documents/list', { params });
    return response.data;
  },

  delete: async (documentId) => {
    const response = await api.delete(`/documents/${documentId}`);
    return response.data;
  },

  getStats: async () => {
    const response = await api.get('/documents/stats');
    return response.data;
  }
};

// Training Progress Service
export const progressService = {
  createSession: async (sessionData) => {
    const response = await api.post('/progress/sessions', sessionData);
    return response.data;
  },

  listSessions: async (lessonTopic = null, limit = 50) => {
    const params = { limit };
    if (lessonTopic) params.lesson_topic = lessonTopic;
    const response = await api.get('/progress/sessions', { params });
    return response.data;
  },

  getSession: async (sessionId) => {
    const response = await api.get(`/progress/sessions/${sessionId}`);
    return response.data;
  },

  createMilestone: async (milestoneData) => {
    const response = await api.post('/progress/milestones', milestoneData);
    return response.data;
  },

  listMilestones: async (completed = null, requiresCheckride = null) => {
    const params = {};
    if (completed !== null) params.completed = completed;
    if (requiresCheckride !== null) params.requires_checkride = requiresCheckride;
    const response = await api.get('/progress/milestones', { params });
    return response.data;
  },

  completeMilestone: async (milestoneId) => {
    const response = await api.put(`/progress/milestones/${milestoneId}/complete`);
    return response.data;
  },

  getStats: async () => {
    const response = await api.get('/progress/stats');
    return response.data;
  }
};

// Training Requirements Service
export const requirementsService = {
  createItem: async (itemData) => {
    const response = await api.post('/requirements/items', itemData);
    return response.data;
  },

  listItems: async (category = null, status = null) => {
    const params = {};
    if (category) params.category = category;
    if (status) params.status = status;
    const response = await api.get('/requirements/items', { params });
    return response.data;
  },

  getItem: async (itemId) => {
    const response = await api.get(`/requirements/items/${itemId}`);
    return response.data;
  },

  updateItem: async (itemId, updates) => {
    const response = await api.put(`/requirements/items/${itemId}`, updates);
    return response.data;
  },

  deleteItem: async (itemId) => {
    const response = await api.delete(`/requirements/items/${itemId}`);
    return response.data;
  },

  getStats: async () => {
    const response = await api.get('/requirements/stats');
    return response.data;
  }
};

export default api;
