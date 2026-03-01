
import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Bot, Activity, Radio, Plus } from 'lucide-react';

const AgentFleetGrid = () => {
    const [agents, setAgents] = useState([]);
    const [loading, setLoading] = useState(true);

    const fetchAgents = async () => {
        try {
            const response = await axios.get('http://localhost:8000/api/agents');
            // Parse the text response which is a hyphenated list
            const rawText = response.data.agents_text;
            if (!rawText) {
                setAgents([]);
                return;
            }

            // Parse list like "- Agent Name (ID: 123)"
            const parsedAgents = rawText
                .split('\n')
                .filter(line => line.trim().startsWith('-'))
                .map(line => {
                    const match = line.match(/- (.*) \(ID: (.*)\)/);
                    if (match) {
                        return { name: match[1], id: match[2] };
                    }
                    return { name: line.replace('-', '').trim(), id: 'unknown' };
                });

            setAgents(parsedAgents);
        } catch (error) {
            console.error('Failed to fetch agents', error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchAgents();
        // Poll every 10 seconds
        const interval = setInterval(fetchAgents, 10000);
        return () => clearInterval(interval);
    }, []);

    return (
        <div className="flex-1 bg-bg-secondary/50 p-6 overflow-y-auto border-l border-border-primary/30 backdrop-blur-sm">
            <div className="flex items-center justify-between mb-6">
                <h2 className="text-xl font-bold flex items-center gap-2 text-accent-primary">
                    <Bot className="w-5 h-5" />
                    Agent Fleet
                </h2>
                <span className="text-xs font-mono text-text-secondary bg-bg-primary px-2 py-1 rounded border border-border-primary/50">
                    {agents.length} ACTIVE
                </span>
            </div>

            {loading ? (
                <div className="text-center text-text-secondary animate-pulse">Scanning Neural Network...</div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    {agents.map((agent, index) => (
                        <div
                            key={index}
                            className="group relative bg-bg-primary/80 border border-border-primary rounded-lg p-4 hover:border-accent-primary transition-all duration-300 hover:shadow-lg hover:shadow-accent-primary/10"
                        >
                            <div className="absolute top-3 right-3">
                                <div className="w-2 h-2 rounded-full bg-green-500 shadow-[0_0_8px_rgba(34,197,94,0.6)] animate-pulse" />
                            </div>

                            <div className="flex flex-col gap-3">
                                <div className="w-10 h-10 rounded-md bg-accent-primary/10 flex items-center justify-center text-accent-primary group-hover:bg-accent-primary group-hover:text-white transition-colors">
                                    <Activity className="w-5 h-5" />
                                </div>

                                <div>
                                    <h3 className="font-semibold text-lg text-text-primary group-hover:text-accent-primary transition-colors truncate">
                                        {agent.name}
                                    </h3>
                                    <p className="text-xs text-text-secondary font-mono truncate">
                                        ID: {agent.id}
                                    </p>
                                </div>

                                <div className="mt-2 text-xs flex gap-2">
                                    <button className="px-2 py-1 rounded bg-bg-secondary hover:bg-bg-secondary/80 text-text-secondary hover:text-text-primary transition-colors text-[10px] uppercase tracking-wider">
                                        Logs
                                    </button>
                                    <button className="px-2 py-1 rounded bg-bg-secondary hover:bg-bg-secondary/80 text-text-secondary hover:text-text-primary transition-colors text-[10px] uppercase tracking-wider">
                                        Config
                                    </button>
                                </div>
                            </div>
                        </div>
                    ))}

                    {/* Create New Placeholder */}
                    <div className="border border-dashed border-border-primary rounded-lg p-4 flex flex-col items-center justify-center gap-2 text-text-secondary hover:text-accent-primary hover:border-accent-primary cursor-pointer transition-all min-h-[140px]">
                        <Plus className="w-6 h-6" />
                        <span className="text-sm font-medium">Deploy New Agent</span>
                    </div>
                </div>
            )}
        </div>
    );
};

export default AgentFleetGrid;
