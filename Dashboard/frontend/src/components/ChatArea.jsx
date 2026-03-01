import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import { Send, Cpu, Sparkles } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const ChatArea = () => {
    const [messages, setMessages] = useState([
        { role: 'system', content: 'Sovereign Incubator initialized. Builder Mode Online.' }
    ]);
    const [input, setInput] = useState('');
    const [loading, setLoading] = useState(false);
    const messagesEndRef = useRef(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    const handleSend = async (e) => {
        e.preventDefault();
        if (!input.trim()) return;

        const userMsg = { role: 'user', content: input };
        setMessages(prev => [...prev, userMsg]);
        setInput('');
        setLoading(true);

        try {
            const res = await axios.post('http://localhost:8000/api/chat', { message: userMsg.content });
            const botMsg = { role: 'bot', content: res.data.response };
            setMessages(prev => [...prev, botMsg]);

            // Visual confirmation check (if tool usage is detected in text, we could show a popup, 
            // but for now, the message itself is the confirmation).
            // Example: "SUCCESS: Agent 'X' created..."
        } catch (error) {
            const errorMsg = error.response?.data?.detail || "Error: Could not reach Jarvis.";
            setMessages(prev => [...prev, { role: 'error', content: errorMsg }]);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="flex-1 flex flex-col h-full relative">
            {/* Header */}
            <div className="h-16 border-b border-gray-800 flex items-center px-8 bg-bg-primary/80 backdrop-blur-md z-10">
                <Cpu className="text-accent mr-3" size={20} />
                <h1 className="text-lg font-semibold tracking-wide text-white">JARVIS INTERFACE</h1>
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-8 space-y-6 custom-scrollbar">
                {messages.map((msg, idx) => (
                    <motion.div
                        key={idx}
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
                    >
                        <div className={`max-w-2xl p-4 rounded-2xl ${msg.role === 'user'
                            ? 'bg-bg-secondary border border-gray-700 text-white rounded-tr-sm'
                            : msg.role === 'error'
                                ? 'bg-red-900/20 border border-red-500/50 text-red-200'
                                : 'bg-transparent border border-accent/20 text-gray-200 rounded-tl-sm shadow-[0_0_20px_rgba(0,255,157,0.05)]'
                            }`}>
                            <div className="whitespace-pre-wrap leading-relaxed">
                                {msg.content}
                            </div>
                        </div>
                    </motion.div>
                ))}
                {loading && (
                    <div className="flex justify-start">
                        <div className="bg-transparent border border-accent/20 p-4 rounded-2xl rounded-tl-sm flex items-center gap-2">
                            <motion.div
                                animate={{ rotate: 360 }}
                                transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
                            >
                                <Sparkles size={16} className="text-accent" />
                            </motion.div>
                            <span className="text-sm text-accent-dim animate-pulse">Processing...</span>
                        </div>
                    </div>
                )}
                <div ref={messagesEndRef} />
            </div>

            {/* Input */}
            <div className="p-6 border-t border-gray-800 bg-bg-primary">
                <form onSubmit={handleSend} className="relative max-w-4xl mx-auto">
                    <input
                        type="text"
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        placeholder="Command Jarvis..."
                        className="w-full bg-bg-secondary text-white border border-gray-700 rounded-xl py-4 pl-6 pr-14 focus:outline-none focus:border-accent focus:ring-1 focus:ring-accent transition-all shadow-inner placeholder-gray-600"
                    />
                    <button
                        type="submit"
                        disabled={loading || !input.trim()}
                        className="absolute right-3 top-3 p-2 bg-accent/10 rounded-lg text-accent hover:bg-accent hover:text-black transition-all disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                        <Send size={20} />
                    </button>
                </form>
            </div>
        </div>
    );
};

export default ChatArea;
