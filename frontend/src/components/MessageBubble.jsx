function MessageBubble({ role, text }) {
  const isUser = role === 'user';

  return (
    <div className={`message-row ${isUser ? 'message-row--user' : 'message-row--assistant'}`}>
      <div className={`message-bubble ${isUser ? 'message-bubble--user' : 'message-bubble--assistant'}`}>
        <span className="message-bubble__role">{isUser ? 'You' : 'JARVIS'}</span>
        <p>{text}</p>
      </div>
    </div>
  );
}

export default MessageBubble;
