import React, { useEffect, useState, useRef } from 'react';
import { Terminal, X, ChevronUp, ChevronDown } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const SystemConsole = () => {
    const [logs, setLogs] = useState([]);
    const [isOpen, setIsOpen] = useState(false);
    const logsEndRef = useRef(null);

    useEffect(() => {
        const eventSource = new EventSource('http://localhost:8000/system/logs');

        eventSource.onmessage = (event) => {
            setLogs((prevLogs) => [...prevLogs, event.data]);
        };

        eventSource.onerror = (err) => {
            console.error('EventSource failed:', err);
            eventSource.close();
        };

        return () => {
            eventSource.close();
        };
    }, []);

    useEffect(() => {
        if (isOpen) {
            logsEndRef.current?.scrollIntoView({ behavior: 'smooth' });
        }
    }, [logs, isOpen]);

    return (
        <>
            {/* Toggle Button (Visible when closed) */}
            <AnimatePresence>
                {!isOpen && (
                    <motion.button
                        initial={{ y: 100, opacity: 0 }}
                        animate={{ y: 0, opacity: 1 }}
                        exit={{ y: 100, opacity: 0 }}
                        onClick={() => setIsOpen(true)}
                        className="fixed bottom-4 right-4 bg-[#050505] border border-[#39FF14] text-[#39FF14] p-3 rounded-full shadow-[0_0_15px_rgba(57,255,20,0.3)] hover:bg-[#39FF14]/10 transition-colors z-50 flex items-center gap-2"
                    >
                        <Terminal size={18} />
                        <span className="text-xs font-mono font-bold">SYS_LOGS</span>
                    </motion.button>
                )}
            </AnimatePresence>

            {/* Console Window */}
            <AnimatePresence>
                {isOpen && (
                    <motion.div
                        initial={{ height: 0 }}
                        animate={{ height: "12rem" }} // h-48 is 12rem
                        exit={{ height: 0 }}
                        transition={{ type: "spring", stiffness: 300, damping: 30 }}
                        className="w-full bg-[#0a0a0a]/95 backdrop-blur-md border-t border-[#39FF14]/50 flex flex-col shadow-2xl overflow-hidden shrink-0"
                    >
                        {/* Header */}
                        <div className="flex items-center justify-between px-4 py-2 bg-[#050505] border-b border-[#39FF14]/20 shrink-0">
                            <div className="flex items-center gap-2 text-[#39FF14]">
                                <Terminal size={14} />
                                <span className="text-xs font-mono font-bold tracking-widest">SYSTEM CONSOLE // REAL-TIME</span>
                            </div>
                            <div className="flex items-center gap-2">
                                <button
                                    onClick={() => setLogs([])}
                                    className="p-1 hover:bg-[#39FF14]/10 rounded text-[#39FF14]/70 hover:text-[#39FF14] text-xs font-mono"
                                >
                                    CLEAR
                                </button>
                                <button
                                    onClick={() => setIsOpen(false)}
                                    className="p-1 hover:bg-[#39FF14]/10 rounded text-[#39FF14] transition-colors"
                                >
                                    <ChevronDown size={18} />
                                </button>
                            </div>
                        </div>

                        {/* Content */}
                        <div className="flex-1 overflow-y-auto p-4 font-mono text-sm custom-scrollbar bg-black/80">
                            {logs.length === 0 && (
                                <div className="text-[#39FF14]/30 italic text-center mt-4">Initializing monitoring subsystems...</div>
                            )}
                            {logs.map((log, index) => (
                                <div key={index} className="mb-1 break-words text-[#39FF14]/90">
                                    <span className="opacity-40 mr-2 text-[10px]">[{new Date().toLocaleTimeString()}]</span>
                                    <span dangerouslySetInnerHTML={{ __html: log.replace(/\n/g, '<br/>') }} />
                                </div>
                            ))}
                            <div ref={logsEndRef} />
                        </div>
                    </motion.div>
                )}
            </AnimatePresence>
        </>
    );
};

export default SystemConsole;
