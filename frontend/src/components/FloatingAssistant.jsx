
import React from 'react';

import {
  Bot,
  MessageCircle,
  Send,
  X,
  Sparkles,
  UserRound,
  Minimize2,
} from 'lucide-react';

export default function FloatingAssistant({ candidateId, onSend }) {
  const [isOpen, setIsOpen] = React.useState(false);
  const [value, setValue] = React.useState('');
  const [busy, setBusy] = React.useState(false);

  const [messages, setMessages] = React.useState([
    {
      role: 'assistant',
      text: "Hi! I'm Pilot. I'm here to help with your career journey. Ask me about your skills, job recommendations, or career direction.",
    },
  ]);

  const messagesEndRef = React.useRef(null);
  const inputRef = React.useRef(null);

  React.useEffect(() => {
    if (isOpen) {
      messagesEndRef.current?.scrollIntoView({
        behavior: 'smooth',
      });
    }
  }, [messages, busy, isOpen]);

  React.useEffect(() => {
    if (isOpen) {
      inputRef.current?.focus();
    }
  }, [isOpen]);

  const submit = async (event) => {
    event.preventDefault();

    const message = value.trim();

    if (!message || busy) return;

    if (!candidateId) {
      setMessages((previous) => [
        ...previous,
        {
          role: 'error',
          text: 'Your candidate account is not available. Please refresh the application.',
        },
      ]);

      setValue('');
      return;
    }

    setValue('');

    setMessages((previous) => [
      ...previous,
      {
        role: 'user',
        text: message,
      },
    ]);

    setBusy(true);

    try {
      const result = await onSend(message);

      setMessages((previous) => [
        ...previous,
        {
          role: 'assistant',
          text:
            result?.answer ||
            'Pilot returned an empty response.',
          intent: result?.intent,
          toolUsed: result?.tool_used,
        },
      ]);
    } catch (error) {
      setMessages((previous) => [
        ...previous,
        {
          role: 'error',
          text:
            error?.message ||
            'Pilot could not respond. Please try again.',
        },
      ]);
    } finally {
      setBusy(false);
      inputRef.current?.focus();
    }
  };

  return (
    <div className="floating-assistant">

      {/* CHAT WINDOW */}
      {isOpen && (
        <section
          className="floating-chat-window"
          aria-label="CareerPilot chat"
        >
          {/* HEADER */}
          <header className="floating-chat-header">
            <div className="floating-chat-identity">
              <div className="floating-chat-avatar">
                <Sparkles size={18} />
              </div>

              <div className="floating-chat-title">
                <b>Pilot</b>

                <span>
                  <i />
                  CareerPilot Assistant
                </span>
              </div>
            </div>

            <div className="floating-chat-controls">
              <button
                type="button"
                onClick={() => setIsOpen(false)}
                aria-label="Minimize chat"
                title="Minimize"
              >
                <Minimize2 size={16} />
              </button>

              <button
                type="button"
                onClick={() => setIsOpen(false)}
                aria-label="Close chat"
                title="Close"
              >
                <X size={18} />
              </button>
            </div>
          </header>

          {/* MESSAGES */}
          <div className="floating-chat-messages">
            <div className="floating-chat-date">
              YOUR CAREER COPILOT
            </div>

            {messages.map((message, index) => (
              <div
                key={`${message.role}-${index}`}
                className={`floating-message ${message.role}`}
              >
                <div className="floating-message-avatar">
                  {message.role === 'user' ? (
                    <UserRound size={14} />
                  ) : (
                    <Bot size={15} />
                  )}
                </div>

                <div className="floating-message-content">
                  <div className="floating-message-bubble">
                    {message.text}
                  </div>

                  {message.toolUsed && (
                    <span className="floating-message-meta">
                      Powered by {message.toolUsed}
                    </span>
                  )}

                  {message.intent && (
                    <span className="floating-message-meta">
                      Intent: {message.intent.replaceAll('_', ' ')}
                    </span>
                  )}
                </div>
              </div>
            ))}

            {/* TYPING INDICATOR */}
            {busy && (
              <div className="floating-typing">
                <span />
                <span />
                <span />
                Pilot is thinking...
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* MESSAGE INPUT */}
          <form
            className="floating-chat-composer"
            onSubmit={submit}
          >
            <input
              ref={inputRef}
              value={value}
              onChange={(event) => setValue(event.target.value)}
              placeholder="Ask Pilot anything..."
              maxLength={2000}
              disabled={busy}
              aria-label="Message Pilot"
            />

            <button
              type="submit"
              disabled={!value.trim() || busy}
              aria-label="Send message"
            >
              <Send size={16} />
            </button>
          </form>

          <div className="floating-chat-footer">
            Career guidance powered by your CareerPilot profile
          </div>
        </section>
      )}

      {/* FLOATING LAUNCHER */}
      <button
        type="button"
        className={`floating-chat-launcher ${isOpen ? 'is-open' : ''}`}
        onClick={() => setIsOpen((previous) => !previous)}
        aria-label={isOpen ? 'Close Pilot chat' : 'Open Pilot chat'}
        title="Chat with Pilot"
      >
        {isOpen ? (
          <X size={23} />
        ) : (
          <>
            <MessageCircle size={23} />

            <span className="floating-launcher-sparkle">
              <Sparkles size={11} />
            </span>
          </>
        )}
      </button>
    </div>
  );
}
