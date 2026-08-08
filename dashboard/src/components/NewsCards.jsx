import React from 'react';
import SourceCloud from './SourceCloud';

const NewsCards = ({ clusters, onCardClick }) => {
  if (!clusters || clusters.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-96 text-slate-500">
        <div className="relative mb-6">
          <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
          <div className="absolute top-0 left-0 animate-ping rounded-full h-12 w-12 border border-blue-500/50"></div>
        </div>
        <p className="font-mono text-xs uppercase tracking-[0.3em] text-blue-400 animate-pulse">
          Syncing with Beast Core...
        </p>
      </div>
    );
  }

  const getHeatStyle = (cluster) => {
    const isPolitics = cluster.display_type === "Politics" || cluster.category === "Politics";
    const label = cluster.analysis?.label || "";
    
    if (isPolitics) {
      if (label.includes("Left")) return "border-blue-500/40 shadow-blue-900/10 hover:border-blue-400 bg-gradient-to-br from-slate-900 to-blue-900/20";
      if (label.includes("Right")) return "border-red-500/40 shadow-red-900/10 hover:border-red-400 bg-gradient-to-br from-slate-900 to-red-900/20";
    } else {
      if (cluster.mood === "Positive") return "border-emerald-500/40 shadow-emerald-900/10 hover:border-emerald-400 bg-gradient-to-br from-slate-900 to-emerald-900/20";
      if (cluster.mood === "Negative") return "border-rose-500/40 shadow-rose-900/10 hover:border-rose-400 bg-gradient-to-br from-slate-900 to-rose-900/20";
    }
    return "border-slate-800 shadow-black/50 hover:border-blue-500/60 bg-slate-900";
  };

  const getBadgeStyle = (cluster) => {
    const isPolitics = cluster.display_type === "Politics" || cluster.category === "Politics";
    if (isPolitics) return "bg-purple-500/20 text-purple-400 border-purple-500/30";
    
    const moodMap = {
      Positive: "bg-emerald-500/20 text-emerald-400 border-emerald-500/30",
      Negative: "bg-rose-500/20 text-rose-400 border-rose-500/30",
      Neutral: "bg-blue-500/20 text-blue-400 border-blue-500/30",
    };
    return moodMap[cluster.mood] || moodMap.Neutral;
  };

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8 p-2">
      {clusters.map((cluster, index) => {
        const isPolitics = cluster.display_type === "Politics" || cluster.category === "Politics";
        const finalCategory = isPolitics ? "POLITICS" : (cluster.category || "GENERAL");
        
        const metricLabel = isPolitics ? "POLITICAL BIAS" : "SENTIMENT MOOD";
        const metricValue = isPolitics ? cluster.analysis?.label : cluster.mood;
        const clusterKey = cluster.cluster_id || `cluster-${index}`;

        return (
          <div 
            key={clusterKey} 
            onClick={() => onCardClick && onCardClick(cluster)}
            className={`group relative cursor-pointer border rounded-2xl p-6 transition-all duration-500 hover:scale-[1.03] hover:-translate-y-1 active:scale-[0.97] ${getHeatStyle(cluster)}`}
          >
            <div className="flex justify-between items-start mb-5">
              <div className="flex flex-col gap-2">
                <span className={`text-[9px] font-black px-2.5 py-1 rounded border tracking-widest self-start ${getBadgeStyle(cluster)}`}>
                  {finalCategory.toUpperCase()}
                </span>
                <span className="text-[10px] text-slate-500 font-bold tracking-tight">
                  {cluster.article_count || 0} VERIFIED SOURCES
                </span>
              </div>
              
              <div className="text-right">
                <p className="text-[9px] text-blue-500 font-black uppercase tracking-tighter opacity-80">
                  {metricLabel}
                </p>
                <p className="text-[11px] text-white font-mono font-bold leading-none mt-1">
                  {metricValue?.toUpperCase() || 'NEUTRAL'}
                </p>
              </div>
            </div>

            <h3 className={`font-bold text-lg mb-4 leading-snug transition-colors duration-300 ${
              isPolitics ? 'group-hover:text-purple-400' :
              cluster.mood === 'Positive' ? 'group-hover:text-emerald-400' : 
              cluster.mood === 'Negative' ? 'group-hover:text-rose-400' : 
              'group-hover:text-blue-400'
            } text-slate-100`}>
              {cluster.title}
            </h3>

            <div className="relative mb-6">
              <span className="absolute -left-3 -top-2 text-4xl text-slate-800 font-serif leading-none select-none italic opacity-50">“</span>
              <p className="text-slate-400 text-sm leading-relaxed pl-4 italic line-clamp-4 group-hover:text-slate-300 transition-colors">
                {cluster.summary || "Generating intelligence report..."}
              </p>
            </div>

            <div className="pt-5 border-t border-white/5">
              <div className="flex justify-between items-center mb-4">
                <p className="text-[9px] text-slate-600 uppercase font-black tracking-[0.2em]">Source Lineage</p>
                <div className="flex gap-3">
                   {isPolitics && <span className="text-[9px] text-slate-500 font-mono bg-slate-950 px-1.5 py-0.5 rounded">Spec: {cluster.analysis?.spectrum || 0}</span>}
                   {!isPolitics && <span className="text-[9px] text-slate-500 font-mono bg-slate-950 px-1.5 py-0.5 rounded">Score: {cluster.sentiment_score || 0}</span>}
                </div>
              </div>
              
              <SourceCloud sources={cluster.sources_data || cluster.sources || []} />
              
              <div className="mt-4 flex justify-end items-center h-4">
                {/* --- FIX START: Actionable Button --- */}
                <button 
                  onClick={(e) => {
                    e.stopPropagation(); // Stops the main card click from firing
                    onCardClick && onCardClick(cluster);
                  }}
                  className={`text-[10px] font-black tracking-widest animate-pulse transition-all duration-300 transform translate-x-4 opacity-0 group-hover:translate-x-0 group-hover:opacity-100 ${
                    isPolitics ? 'text-purple-500 hover:text-purple-300' : 'text-blue-500 hover:text-blue-300'
                  } cursor-pointer z-10`}
                >
                  FULL REPORT →
                </button>
                {/* --- FIX END --- */}
              </div>
            </div>
            
            <div className="absolute inset-0 rounded-2xl bg-gradient-to-b from-white/[0.03] to-transparent pointer-events-none"></div>
          </div>
        );
      })}
    </div>
  );
};

export default NewsCards;