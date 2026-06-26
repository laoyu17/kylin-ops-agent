function getApiToken() {
  const envToken = import.meta.env.VITE_KYLIN_AGENT_API_TOKEN
  if (envToken) {
    return envToken
  }
  if (typeof window !== 'undefined') {
    return window.localStorage.getItem('kylinAgentToken')
  }
  return null
}

export async function request(path, options = {}) {
  const token = getApiToken()
  if (!token) {
    throw new Error('Kylin Agent API token is not configured.')
  }
  const response = await fetch(path, {
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`,
      ...(options.headers || {}),
    },
    ...options,
  })
  if (!response.ok) {
    const detail = await response.text()
    throw new Error(detail || `request failed: ${response.status}`)
  }
  return response.status === 204 ? null : response.json()
}

export function openTaskStream(taskId, onMessage) {
  const token = getApiToken()
  if (!token) {
    throw new Error('Kylin Agent API token is not configured.')
  }
  const encoded = encodeURIComponent(token)
  const stream = new EventSource(`/api/tasks/${taskId}/stream?access_token=${encoded}`)
  stream.addEventListener('task', (event) => {
    onMessage(JSON.parse(event.data))
  })
  return stream
}
