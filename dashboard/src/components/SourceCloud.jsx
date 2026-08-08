import React from 'react';

const SourceCloud = ({ sources }) => {
  // Guard against empty or null sources
  if (!sources || !Array.isArray(sources)) return null;

  return (
    <div className="flex flex-wrap gap-2">
      {sources.map((source, index) => {
        // If source is an object {name, bias, neutrality}, we want the name
        const sourceName = typeof source === 'object' ? source.name : source;
        
        return (
          <span 
            key={index} 
            className="text-[9px] font-bold text-slate-400 bg-slate-950 px-2 py-1 rounded border border-slate-800 hover:border-blue-500/50 transition-colors"
          >
            {sourceName}
          </span>
        );
      })}
    </div>
  );
};

export default SourceCloud;