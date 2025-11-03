import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { MessageSquare, Send, Download, Menu, Database, FileText } from 'lucide-react';
import { Button } from '../components/ui/button';
import { Card } from '../components/ui/card';
import { Textarea } from '../components/ui/textarea';
import { useNavigate } from 'react-router-dom';
import Sidebar from '../components/Sidebar';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const ChatPage = () => {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId] = useState(() => `session_${Date.now()}`);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const messagesEndRef = useRef(null);
  const navigate = useNavigate();

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    loadChatHistory();
  }, []);

  const loadChatHistory = async () => {
    try {
      const response = await axios.get(`${API}/chat/history/${sessionId}`);
      setMessages(response.data);
    } catch (error) {
      console.error('Failed to load chat history:', error);
    }
  };

  const sendMessage = async () => {
    if (!inputMessage.trim()) return;

    const userMessage = {
      role: 'user',
      content: inputMessage,
      timestamp: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);

    try {
      const response = await axios.post(`${API}/chat`, {
        message: inputMessage,
        session_id: sessionId
      });

      const aiMessage = {
        role: 'assistant',
        content: response.data.response,
        timestamp: response.data.timestamp
      };

      setMessages(prev => [...prev, aiMessage]);
    } catch (error) {
      console.error('Failed to send message:', error);
      const errorMessage = {
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date().toISOString()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const exportChat = () => {
    const chatText = messages.map(msg => 
      `${msg.role.toUpperCase()}: ${msg.content}\n${new Date(msg.timestamp).toLocaleString()}\n\n`
    ).join('');
    
    const blob = new Blob([chatText], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `chat_export_${sessionId}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="flex h-screen bg-gradient-to-br from-slate-50 to-slate-100">
      <Sidebar isOpen={sidebarOpen} onToggle={() => setSidebarOpen(!sidebarOpen)} />
      
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <div className="bg-white border-b border-slate-200 px-6 py-4 flex items-center justify-between shadow-sm">
          <div className="flex items-center gap-4">
            {!sidebarOpen && (
              <Button
                data-testid="toggle-sidebar-btn"
                variant="ghost"
                size="icon"
                onClick={() => setSidebarOpen(true)}
              >
                <Menu className="h-5 w-5" />
              </Button>
            )}
            <div className="flex items-center gap-3">
              <div className="p-2 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-lg">
                <MessageSquare className="h-6 w-6 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-slate-800" style={{fontFamily: 'Space Grotesk, sans-serif'}}>CorpIntel Chat</h1>
                <p className="text-sm text-slate-500">Your AI-powered corporate assistant</p>
              </div>
            </div>
          </div>
          <Button
            data-testid="export-chat-btn"
            onClick={exportChat}
            variant="outline"
            className="gap-2"
            disabled={messages.length === 0}
          >
            <Download className="h-4 w-4" />
            Export Chat
          </Button>
        </div>

        {/* Chat Messages */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4">
          {messages.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full text-center">
              <div className="p-6 bg-white rounded-2xl shadow-lg mb-6">
                <MessageSquare className="h-16 w-16 text-blue-500 mx-auto mb-4" />
              </div>
              <h2 className="text-2xl font-bold text-slate-700 mb-2" style={{fontFamily: 'Space Grotesk, sans-serif'}}>Welcome to CorpIntel Chat</h2>
              <p className="text-slate-500 max-w-md mb-6">Ask me anything about your company data - HR, Finance, Projects, and more!</p>
              <div className="flex flex-wrap gap-3 justify-center">
                <Button
                  data-testid="sample-question-orion"
                  variant="outline"
                  onClick={() => setInputMessage("What is the status of Project Orion?")}
                  className="text-sm"
                >
                  Project Orion status?
                </Button>
                <Button
                  data-testid="sample-question-hr"
                  variant="outline"
                  onClick={() => setInputMessage("Tell me about the HR team")}
                  className="text-sm"
                >
                  HR team info
                </Button>
                <Button
                  data-testid="sample-question-budget"
                  variant="outline"
                  onClick={() => setInputMessage("Show me the current budget status")}
                  className="text-sm"
                >
                  Budget status
                </Button>
              </div>
            </div>
          ) : (
            messages.map((msg, index) => (
              <div
                key={index}
                data-testid={`chat-message-${msg.role}`}
                className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <Card className={`max-w-3xl p-4 ${
                  msg.role === 'user' 
                    ? 'bg-gradient-to-r from-blue-500 to-indigo-600 text-white' 
                    : 'bg-white border border-slate-200 shadow-sm'
                }`}>
                  <div className="flex items-start gap-3">
                    {msg.role === 'assistant' && (
                      <div className="p-2 bg-gradient-to-br from-blue-100 to-indigo-100 rounded-lg flex-shrink-0">
                        <MessageSquare className="h-5 w-5 text-blue-600" />
                      </div>
                    )}
                    <div className="flex-1">
                      <p className={`text-sm ${
                        msg.role === 'user' ? 'text-blue-100' : 'text-slate-500'
                      } mb-1`}>
                        {msg.role === 'user' ? 'You' : 'CorpIntel AI'}
                      </p>
                      <p className={`whitespace-pre-wrap ${
                        msg.role === 'user' ? 'text-white' : 'text-slate-700'
                      }`}>
                        {msg.content}
                      </p>
                      <p className={`text-xs mt-2 ${
                        msg.role === 'user' ? 'text-blue-200' : 'text-slate-400'
                      }`}>
                        {new Date(msg.timestamp).toLocaleTimeString()}
                      </p>
                    </div>
                  </div>
                </Card>
              </div>
            ))
          )}
          {isLoading && (
            <div className="flex justify-start" data-testid="loading-indicator">
              <Card className="max-w-3xl p-4 bg-white border border-slate-200">
                <div className="flex items-center gap-3">
                  <div className="p-2 bg-gradient-to-br from-blue-100 to-indigo-100 rounded-lg">
                    <MessageSquare className="h-5 w-5 text-blue-600" />
                  </div>
                  <div className="flex gap-1">
                    <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{animationDelay: '0s'}}></div>
                    <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
                    <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{animationDelay: '0.4s'}}></div>
                  </div>
                </div>
              </Card>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="border-t border-slate-200 bg-white p-6 shadow-lg">
          <div className="max-w-4xl mx-auto flex gap-3">
            <Textarea
              data-testid="chat-input"
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Ask me anything about your company data..."
              className="flex-1 resize-none border-slate-300 focus:border-blue-500 rounded-xl"
              rows={2}
            />
            <Button
              data-testid="send-message-btn"
              onClick={sendMessage}
              disabled={!inputMessage.trim() || isLoading}
              className="px-6 bg-gradient-to-r from-blue-500 to-indigo-600 hover:from-blue-600 hover:to-indigo-700 text-white rounded-xl"
            >
              <Send className="h-5 w-5" />
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ChatPage;
