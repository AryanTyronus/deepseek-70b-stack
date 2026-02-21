import { useEffect, useRef } from 'react';

import MessageBubble from './MessageBubble';

function ChatWindow({ messages, isLoading }) {
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  return (
    <section className="chat-window" aria-live="polite">
      {messages.length === 0 ? (
        <div className="chat-window__empty">
          Ask anything to start your conversation.
        </div>
      ) : (
        messages.map((msg) => (
          <MessageBubble key={msg.id} role={msg.role} text={msg.text} />
        ))
      )}

      {isLoading && (
        <div className="message-row message-row--assistant">
          <div className="message-bubble message-bubble--assistant">
            <span className="message-bubble__role">JARVIS</span>
            <p>Thinking...</p>
          </div>
        </div>
      )}

      <div ref={endRef} />
    </section>
  );
}

export default ChatWindow;
