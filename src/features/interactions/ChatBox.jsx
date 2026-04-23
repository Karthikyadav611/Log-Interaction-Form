import { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { clearInteractionError, sendChatMessage } from './interactionSlice';
import './ChatBox.css';

function ChatBox() {
  const dispatch = useDispatch();
  const { chatMessages, loading, error } = useSelector((state) => state.interaction);
  const [message, setMessage] = useState('');

  const handleSendMessage = async (event) => {
    event.preventDefault();

    if (!message.trim()) {
      return;
    }

    await dispatch(sendChatMessage(message.trim()));
    setMessage('');
  };

  const handleChange = (event) => {
    if (error) {
      dispatch(clearInteractionError());
    }

    setMessage(event.target.value);
  };

  const renderStructuredData = (chat) => {
    if (!chat.data) {
      return null;
    }

    if (Array.isArray(chat.data)) {
      if (chat.data.length === 0) {
        return <div className="chat-data-card">No matching interactions found.</div>;
      }

      return (
        <div className="chat-data-list">
          {chat.data.map((item) => (
            <div className="chat-data-card" key={item.id ?? `${item.doctor_name}-${item.date}`}>
              <strong>{item.doctor_name}</strong>
              <span>Product: {item.product}</span>
              <span>Outcome: {item.outcome}</span>
              <span>Date: {item.date}</span>
            </div>
          ))}
        </div>
      );
    }

    if (chat.intent === 'suggest' && chat.data?.interaction) {
      return (
        <div className="chat-data-card">
          <strong>{chat.data.interaction.doctor_name}</strong>
          <span>Last product: {chat.data.interaction.product}</span>
          <span>Suggested next action: {chat.data.suggested_next_action}</span>
        </div>
      );
    }

    if (chat.data?.doctor_name || chat.data?.product) {
      return (
        <div className="chat-data-card">
          <strong>{chat.data.doctor_name}</strong>
          <span>Product: {chat.data.product}</span>
          <span>Outcome: {chat.data.outcome}</span>
          <span>Date: {chat.data.date}</span>
        </div>
      );
    }

    if (chat.data?.missing_fields || chat.data?.example || chat.data?.error) {
      return (
        <div className="chat-data-card">
          {chat.data.missing_fields ? (
            <span>Missing: {chat.data.missing_fields.join(', ')}</span>
          ) : null}
          {chat.data.example ? <span>Example: {chat.data.example}</span> : null}
          {chat.data.error ? <span>Error: {chat.data.error}</span> : null}
        </div>
      );
    }

    return null;
  };

  return (
    <section className="card chatbox-card">
      <div className="section-heading">
        <div>
          <p className="eyebrow">AI Assistant</p>
          <h2>Capture via chat</h2>
        </div>
        <span className="status-pill">Live</span>
      </div>

      <div className="chat-messages">
        {chatMessages.map((chat) => (
          <div
            key={chat.id}
            className={`chat-message ${chat.role === 'user' ? 'chat-message-user' : 'chat-message-ai'}`}
          >
            <span className="chat-role">{chat.role === 'user' ? 'You' : 'AI'}</span>
            <p>{chat.content}</p>
            {chat.role === 'assistant' ? renderStructuredData(chat) : null}
          </div>
        ))}

        {loading ? (
          <div className="chat-message chat-message-ai typing-indicator">
            <span className="chat-role">AI</span>
            <p>Thinking...</p>
          </div>
        ) : null}
      </div>

      {error ? <p className="form-error chat-error">{error}</p> : null}

      <form className="chat-input-row" onSubmit={handleSendMessage}>
        <input
          type="text"
          value={message}
          onChange={handleChange}
          placeholder="Example: Met Dr. Kumar today, discussed CardioPlus, follow-up next week."
        />
        <button className="primary-button" type="submit" disabled={loading || !message.trim()}>
          Send
        </button>
      </form>
    </section>
  );
}

export default ChatBox;
