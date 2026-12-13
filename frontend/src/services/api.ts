// const API_BASE_URL = 'http://localhost:8000'
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? ''

export interface AgentRequest {
  message: string
}

export interface AgentResponse {
  response: string
}

export async function sendMessage(
  message: string,
): Promise<AgentResponse> {
  const response = await fetch(`${API_BASE_URL}/agent`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ message }),
  })

  if (!response.ok) {
    throw new Error(`API request failed: ${response.status}`)
  }

  return response.json() as Promise<AgentResponse>
}