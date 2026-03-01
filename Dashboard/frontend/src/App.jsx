import React from 'react';
import Sidebar from './components/Sidebar';
import ChatArea from './components/ChatArea';
import SystemConsole from './components/SystemConsole';
import AgentFleetGrid from './components/AgentFleetGrid';

function App() {
  return (
    <div className="flex h-screen w-screen bg-bg-primary text-text-primary overflow-hidden relative">
      <Sidebar />
      <div className="flex-1 flex flex-col h-full relative overflow-hidden">
        {/* Top Half: Agent Grid */}
        <div className="h-1/3 min-h-[250px] border-b border-border-primary/30 shrink-0">
          <AgentFleetGrid />
        </div>

        {/* Bottom Half: Chat Area */}
        <div className="flex-1 overflow-hidden relative">
          <ChatArea />
        </div>

        {/* Overlay Console */}
        <div className="absolute bottom-0 w-full z-50">
          <SystemConsole />
        </div>
      </div>
    </div>
  );
}

export default App;
