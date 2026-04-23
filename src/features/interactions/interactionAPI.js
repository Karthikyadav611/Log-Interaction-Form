import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
});

const normalizeInteractions = (payload) => {
  if (Array.isArray(payload)) {
    return payload;
  }

  if (Array.isArray(payload?.interactions)) {
    return payload.interactions;
  }

  if (Array.isArray(payload?.data)) {
    return payload.data;
  }

  return [];
};

const normalizeChatResponse = (payload) => {
  if (typeof payload === 'string') {
    return {
      message: payload,
      intent: null,
      data: null,
    };
  }

  return {
    message:
      payload?.response ||
      payload?.message ||
      payload?.reply ||
      'AI assistant responded successfully.',
    intent: payload?.intent || null,
    data: payload?.data ?? null,
  };
};

export const getInteractions = async () => {
  const response = await api.get('/interactions');
  return normalizeInteractions(response.data);
};

export const postInteraction = async (interactionData) => {
  const payload = {
    doctor_name: interactionData.doctorName,
    date: interactionData.date,
    interaction_time: interactionData.time || null,
    interaction_type: interactionData.interactionType,
    attendees_names: interactionData.attendeesNames,
    sentiment: interactionData.sentiment,
    product: interactionData.productDiscussed,
    notes: interactionData.notes,
    outcome: interactionData.outcome,
  };

  const response = await api.post('/log-form', payload);
  return response.data?.data ?? response.data;
};

export const postChatMessage = async (message) => {
  const response = await api.post('/chat', { message });
  return normalizeChatResponse(response.data);
};

export const putInteraction = async ({ id, updatedData }) => {
  const payload = {
    ...(updatedData.doctorName ? { doctor_name: updatedData.doctorName } : {}),
    ...(updatedData.date ? { date: updatedData.date } : {}),
    ...(updatedData.time ? { interaction_time: updatedData.time } : {}),
    ...(updatedData.interactionType ? { interaction_type: updatedData.interactionType } : {}),
    ...(updatedData.attendeesNames ? { attendees_names: updatedData.attendeesNames } : {}),
    ...(updatedData.sentiment ? { sentiment: updatedData.sentiment } : {}),
    ...(updatedData.productDiscussed ? { product: updatedData.productDiscussed } : {}),
    ...(updatedData.notes ? { notes: updatedData.notes } : {}),
    ...(updatedData.summary ? { summary: updatedData.summary } : {}),
    ...(updatedData.outcome ? { outcome: updatedData.outcome } : {}),
  };

  const response = await api.put(`/interaction/${id}`, payload);
  return response.data?.data ?? response.data;
};

export default api;
