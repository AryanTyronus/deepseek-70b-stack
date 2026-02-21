const CHAT_ENDPOINT = 'http://localhost:8000/chat';

export async function sendChatMessage(message) {
  const response = await fetch(CHAT_ENDPOINT, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ message }),
  });

  if (!response.ok) {
    let detail = 'Request failed';
    try {
      const data = await response.json();
      detail = data.detail || detail;
    } catch {
      // ignore json parse failures and use default detail
    }
    throw new Error(detail);
  }

  const data = await response.json();
  return data.response;
}
