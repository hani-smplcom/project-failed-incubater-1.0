import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Bot, RefreshCw } from 'lucide-react';
import { motion } from 'framer-motion';

const Sidebar = () => {
    const [agents, setAgents] = useState([]);
    const [loading, setLoading] = useState(false);
    const [cost, setCost] = useState(0);

    const fetchAgents = async () => {
        setLoading(true);
        try {
            const res = await axios.get('http://localhost:8000/api/agents');
            const rawText = res.data.agents_text || "";
            const agentLines = rawText.split('\n').filter(line => line.trim() !== "");
            setAgents(agentLines);
        } catch (error) {
            console.error("Failed to fetch agents", error);
        } finally {
            setLoading(false);
        }
    };

    const fetchCost = async () => {
        try {
            const res = await axios.get('http://localhost:8000/api/cost');
            setCost(res.data.total_cost);
        } catch (error) {
            console.error("Failed to fetch cost", error);
        }
    };

    useEffect(() => {
        fetchAgents();
        fetchCost();
        const interval = setInterval(fetchCost, 5000);
        return () => clearInterval(interval);
    }, []);

    return (
        <div className="w-80 h-full bg-bg-secondary border-r border-gray-800 p-6 flex flex-col">
            <div className="flex justify-between items-center mb-8">
                <h2 className="text-xl font-bold text-accent tracking-wider">AGENTS</h2>
                <button onClick={fetchAgents} className="p-2 hover:bg-gray-800 rounded-full transition-colors">
                    <RefreshCw size={18} className={loading ? "animate-spin text-gray-400" : "text-gray-400"} />
                </button>
            </div>

            <div className="space-y-4 overflow-y-auto pr-2 custom-scrollbar flex-1">
                {agents.length === 0 && !loading && (
                    <div className="text-text-secondary text-sm italic">No active agents found.</div>
                )}

                {agents.map((agent, index) => (
                    <motion.div
                        key={index}
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: index * 0.1 }}
                        className="bg-gray-900/50 p-4 rounded-xl border border-gray-800 hover:border-accent/50 transition-all hover:shadow-[0_0_15px_rgba(0,255,157,0.1)] group relative overflow-hidden"
                    >
                        <div className="absolute top-0 left-0 w-1 h-full bg-gradient-to-b from-accent to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />
                        <div className="flex items-center gap-3">
                            <div className="p-2 bg-gray-800 rounded-lg group-hover:bg-accent/10 transition-colors">
                                <Bot size={20} className="text-accent" />
                            </div>
                            <div className="text-sm font-medium text-gray-200 truncate">
                                {agent.replace(/^- /, '')}
                            </div>
                        </div>
                    </motion.div>
                ))}
            </div>

            <div className="mt-auto pt-6 border-t border-gray-800">
                <div className="flex justify-between items-center mb-2">
                    <span className="text-xs text-text-secondary uppercase tracking-widest">Session Cost</span>
                    <span className="text-sm font-mono text-accent">${cost.toFixed(4)}</span>
                </div>
                <div className="text-xs text-text-secondary uppercase tracking-widest text-center opacity-50">
                    Sovereign System v1.0
                </div>
            </div>
        </div>
    );
};

export default Sidebar;
