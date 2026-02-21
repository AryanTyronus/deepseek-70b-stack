import { useMemo, useState } from 'react';

import Navbar from './components/Navbar';
import ChatWindow from './components/ChatWindow';
import ChatInput from './components/ChatInput';
import { sendChatMessage } from './services/api';

function App() {
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  const canSubmit = useMemo(() => !isLoading, [isLoading]);

  const handleSendMessage = async (text) => {
    const userMessage = {
      id: crypto.randomUUID(),
      role: 'user',
      text,
    };

    setMessages((prev) => [...prev, userMessage]);
    setError('');
    setIsLoading(true);

    try {
      const assistantReply = await sendChatMessage(text);
      setMessages((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          role: 'assistant',
          text: assistantReply,
        },
      ]);
    } catch (err) {
      setError(err.message || 'Unable to contact backend');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="app-shell">
      <Navbar />

      <main className="chat-panel">
        <ChatWindow messages={messages} isLoading={isLoading} />
        {error && <p className="error-banner">Error: {error}</p>}
        <ChatInput onSubmit={handleSendMessage} disabled={!canSubmit} />
      </main>
    </div>
  );
}

export default App;
