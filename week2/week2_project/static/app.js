const { useEffect, useRef, useState } = React;

const suggestions = [
  { label: 'CAREER SNAPSHOT', text: 'What kind of engineer are you becoming?' },
  { label: 'TECHNICAL', text: 'What are your strongest technical skills?' },
  { label: 'PROJECTS', text: 'Which project best shows how you solve problems?' },
  { label: 'NEXT STEP', text: 'What would you bring to a collaborative team?' },
  { label: 'EXPERIENCE', text: 'Tell me about your research and leadership experience.' },
];

const SESSION_KEY = 'deep-virtual-assistant-sessions';

function loadSessions() {
  try {
    const savedSessions = JSON.parse(localStorage.getItem(SESSION_KEY)) || [];
    return savedSessions.map((session) => ({
      ...session,
      createdAt: session.createdAt || Date.now(),
      messages: Array.isArray(session.messages) && session.messages.length
        ? session.messages
        : [{ role: 'user', content: session.title }],
    }));
  } catch { return []; }
}

function formatSessionTime(timestamp) {
  const date = new Date(timestamp);
  if (Number.isNaN(date.getTime())) return 'Unknown time';
  const time = date.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
  const today = new Date();
  const isToday = date.toDateString() === today.toDateString();
  const yesterday = new Date(today);
  yesterday.setDate(today.getDate() - 1);
  if (isToday) return `Today, ${time}`;
  if (date.toDateString() === yesterday.toDateString()) return `Yesterday, ${time}`;
  return `${date.toLocaleDateString([], { month: 'short', day: 'numeric', year: 'numeric' })}, ${time}`;
}

function renderAssistantContent(content) {
  const normalized = content
    .replace(/<br\s*\/?>/gi, '<br>')
    .replace(/(\*\*[^|\n]+\*\*)\s+\|/g, '$1\n|')
    .replace(/\|\s*\|/g, '|\n|');
  const html = window.marked?.parse(normalized, { breaks: true, gfm: true }) || content;
  const safeHtml = window.DOMPurify?.sanitize(html) || html;
  return React.createElement('div', { dangerouslySetInnerHTML: { __html: safeHtml } });
}

function getFollowUps(messages) {
  const asked = messages.filter((message) => message.role === 'user').map((message) => message.content.toLowerCase()).join(' ');
  if (asked.includes('project')) return ['What technical skills did I use in that project?', 'What was the hardest problem I solved?', 'How did I collaborate with the team?', 'What would I improve next time?', 'Tell me about my research experience.'];
  if (asked.includes('skill') || asked.includes('technical')) return ['Which project best demonstrates my technical skills?', 'How do I approach a difficult engineering problem?', 'What are my strongest collaboration skills?', 'How have I used research in my work?', 'What kind of AI role suits me?'];
  if (asked.includes('team') || asked.includes('leadership') || asked.includes('work')) return ['Tell me about my research and leadership experience.', 'How do I contribute to a collaborative team?', 'What is my approach to project ownership?', 'What are my professional strengths?', 'Which technical project can I discuss in an interview?'];
  return ['What are my strongest technical skills?', 'Which AI projects have I worked on?', 'Tell me about my education.', 'How do I approach problem solving?', 'What would I bring to a collaborative team?'];
}

function App() {
  const [messages, setMessages] = useState([]);
  const [sessions, setSessions] = useState(loadSessions);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [darkMode, setDarkMode] = useState(() => localStorage.getItem('deep-theme') === 'dark');
  const [menuOpen, setMenuOpen] = useState(false);
  const endRef = useRef(null);
  const inputRef = useRef(null);
  const activeSessionId = useRef(null);

  useEffect(() => {
    fetch('/history').then((response) => response.json()).then((data) => setMessages(data.messages || [])).catch(() => {});
  }, []);

  useEffect(() => { endRef.current?.scrollIntoView({ behavior: 'smooth' }); }, [messages, loading]);
  useEffect(() => {
    document.body.classList.toggle('dark', darkMode);
    localStorage.setItem('deep-theme', darkMode ? 'dark' : 'light');
  }, [darkMode]);

  function saveSession(nextMessages) {
    const firstUser = nextMessages.find((message) => message.role === 'user');
    if (!firstUser) return;
    const count = nextMessages.filter((message) => message.role === 'user').length;
    const existingSession = sessions.find((item) => item.id === activeSessionId.current);
    const session = {
      id: activeSessionId.current || Date.now(),
      title: existingSession?.title || firstUser.content,
      count,
      createdAt: existingSession?.createdAt || Date.now(),
      messages: nextMessages,
    };
    activeSessionId.current = session.id;
    const nextSessions = [session, ...sessions.filter((item) => item.id !== session.id)].slice(0, 12);
    setSessions(nextSessions);
    localStorage.setItem(SESSION_KEY, JSON.stringify(nextSessions));
  }

  function openSession(session) {
    activeSessionId.current = session.id;
    setMessages(session.messages || [{ role: 'user', content: session.title }]);
    setError('');
    setMenuOpen(false);
    inputRef.current?.focus();
  }

  async function sendMessage(event, value = input) {
    event?.preventDefault();
    const text = value.trim();
    if (!text || loading) return;
    setInput(''); setError(''); setLoading(true);
    const optimistic = [...messages, { role: 'user', content: text }];
    setMessages(optimistic);
    try {
      const response = await fetch('/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ message: text }) });
      if (!response.ok || !response.body) {
        const data = await response.json().catch(() => ({}));
        throw new Error(data.error || 'The assistant could not respond.');
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';
      let streamedReply = '';
      setMessages([...optimistic, { role: 'assistant', content: '' }]);

      while (true) {
        const { value, done } = await reader.read();
        buffer += decoder.decode(value || new Uint8Array(), { stream: !done });
        const records = buffer.split('\n');
        buffer = records.pop() || '';
        for (const record of records) {
          if (!record.trim()) continue;
          const data = JSON.parse(record);
          if (data.error) throw new Error(data.error);
          if (data.token) {
            streamedReply += data.token;
            setMessages([...optimistic, { role: 'assistant', content: streamedReply }]);
          }
          if (data.done) {
            const complete = [...optimistic, { role: 'assistant', content: data.reply || streamedReply }];
            setMessages(complete); saveSession(complete);
          }
        }
        if (done) break;
      }
    } catch (requestError) {
      setError(requestError.message); setMessages(messages);
    } finally { setLoading(false); inputRef.current?.focus(); }
  }

  async function newChat() {
    if (loading) return;
    await fetch('/reset', { method: 'POST' });
    activeSessionId.current = null;
    setMessages([]); setError(''); setInput(''); setMenuOpen(false); inputRef.current?.focus();
  }

  function handleKeyDown(event) {
    if (event.key === 'Enter' && !event.shiftKey) { event.preventDefault(); sendMessage(event); }
  }

  const hasMessages = messages.length > 0;
  return React.createElement('div', { className: 'app-shell' },
    menuOpen && React.createElement('button', { className: 'menu-overlay', 'aria-label': 'Close menu', onClick: () => setMenuOpen(false) }),
    React.createElement('aside', { className: `sidebar${menuOpen ? ' menu-open' : ''}` },
      React.createElement('div', { className: 'drawer-header' }, React.createElement('div', null, React.createElement('div', { className: 'brand' }, React.createElement('div', { className: 'brand-mark' }, 'D'), React.createElement('div', { className: 'brand-name' }, 'deep', React.createElement('span', null, ' / virtually'))), React.createElement('div', { className: 'assistant-owner' }, "Deep Shrestha's virtual assistant")), React.createElement('button', { className: 'drawer-close', onClick: () => setMenuOpen(false), 'aria-label': 'Close menu', title: 'Close menu' }, React.createElement('i', { 'data-lucide': 'x', width: 18 }))),
      React.createElement('button', { className: 'new-chat', onClick: newChat }, React.createElement('i', { 'data-lucide': 'plus', width: 15 }), 'New conversation'),
      React.createElement('div', { className: 'history-label' }, 'Your conversations'),
      sessions.length ? React.createElement('div', { className: 'session-list' }, sessions.map((session) => React.createElement('button', { className: `session${activeSessionId.current === session.id ? ' active' : ''}`, key: session.id, onClick: () => openSession(session) }, React.createElement('i', { className: 'session-icon', 'data-lucide': 'message-circle', width: 14 }), React.createElement('span', { className: 'session-copy' }, React.createElement('span', { className: 'session-title' }, session.title), React.createElement('span', { className: 'session-meta' }, `${session.count} question${session.count === 1 ? '' : 's'} · ${formatSessionTime(session.createdAt)}`))))) : React.createElement('p', { className: 'empty-history' }, 'Your questions will appear here as you explore Deep’s work.'),
      React.createElement('div', { className: 'sidebar-footer' }, React.createElement('strong', null, 'A thoughtful proxy for Deep.'), 'Ask about education, projects, skills, or how he works.', React.createElement('div', { className: 'profile-links' }, React.createElement('a', { href: 'https://www.linkedin.com/in/deep-shrestha-03aab929/', target: '_blank', rel: 'noreferrer' }, 'LinkedIn'), React.createElement('a', { href: 'https://github.com/deepshresthaa', target: '_blank', rel: 'noreferrer' }, 'GitHub')))
    ),
    React.createElement('main', { className: 'main' },
      React.createElement('header', { className: 'topbar' }, React.createElement('button', { className: 'menu-toggle', onClick: () => setMenuOpen(true), 'aria-label': 'Open menu', title: 'Open menu' }, React.createElement('i', { 'data-lucide': 'menu', width: 19 })), React.createElement('div', { className: 'eyebrow' }, 'Personal knowledge assistant'), React.createElement('div', { className: 'topbar-actions' }, React.createElement('div', { className: 'status' }, React.createElement('span', { className: 'status-dot' }), 'Online'), React.createElement('button', { className: 'theme-toggle', onClick: () => setDarkMode(!darkMode), 'aria-label': darkMode ? 'Switch to light mode' : 'Switch to dark mode', title: darkMode ? 'Light mode' : 'Dark mode' }, React.createElement('i', { 'data-lucide': darkMode ? 'sun' : 'moon', width: 15 })))),
      React.createElement('div', { className: 'chat-wrap' },
        React.createElement('div', { className: 'chat-scroll' }, !hasMessages ? React.createElement('section', { className: 'welcome' }, React.createElement('div', { className: 'welcome-kicker' }, 'A conversation with Deep'), React.createElement('h1', null, 'Ask about the mind behind the work.'), React.createElement('p', null, 'I’m Deep’s virtual assistant. Explore his background, technical instincts, and the projects that have shaped how he thinks.'), React.createElement('div', { className: 'suggestions' }, suggestions.map((suggestion) => React.createElement('button', { className: 'suggestion', key: suggestion.text, onClick: () => sendMessage(null, suggestion.text) }, React.createElement('span', { className: 'suggestion-label' }, suggestion.label), React.createElement('span', { className: 'suggestion-text' }, suggestion.text, '  ↗'))))) : React.createElement('div', { className: 'messages' }, messages.map((message, index) => React.createElement('div', { className: `message ${message.role}`, key: `${message.role}-${index}` }, React.createElement('div', { className: 'avatar' }, message.role === 'assistant' ? 'D' : 'YOU'), React.createElement('div', { className: 'bubble' }, message.role === 'assistant' ? renderAssistantContent(message.content) : message.content)))), loading && React.createElement('div', { className: 'message assistant' }, React.createElement('div', { className: 'avatar' }, 'D'), React.createElement('div', { className: 'typing' }, React.createElement('i'), React.createElement('i'), React.createElement('i'))), error && React.createElement('div', { className: 'message assistant error' }, React.createElement('div', { className: 'avatar' }, '!'), React.createElement('div', { className: 'bubble' }, error)), hasMessages && !loading && React.createElement('div', { className: 'follow-ups' }, React.createElement('div', { className: 'follow-up-label' }, 'Ask something else'), React.createElement('div', { className: 'follow-up-list' }, getFollowUps(messages).map((followUp) => React.createElement('button', { className: 'follow-up', key: followUp, onClick: () => sendMessage(null, followUp) }, followUp)))), React.createElement('div', { ref: endRef })),
        React.createElement('div', { className: 'composer-area' }, React.createElement('form', { className: 'composer', onSubmit: sendMessage }, React.createElement('textarea', { ref: inputRef, value: input, onChange: (event) => setInput(event.target.value), onKeyDown: handleKeyDown, placeholder: 'Ask something about Deep...', 'aria-label': 'Ask something about Deep', disabled: loading, rows: 2 }), React.createElement('button', { className: 'send', type: 'submit', disabled: loading || !input.trim(), 'aria-label': 'Send message' }, React.createElement('i', { 'data-lucide': 'arrow-up', width: 17 }))), React.createElement('div', { className: 'composer-hint' }, 'ENTER TO SEND  ·  SHIFT + ENTER FOR A NEW LINE'))
      )
    )
  );
}

ReactDOM.createRoot(document.getElementById('root')).render(React.createElement(App));
setInterval(() => window.lucide?.createIcons(), 250);
