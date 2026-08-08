import React from 'react';

const AnalysisModal = ({ article, onClose }) => {
  if (!article) return null;

  // 1. Extract analysis and logic flag safely
  const analysis = article.analysis || {};
  const isPolitics = article.display_type === "Politics";
  
  const { 
    spectrum = 0, 
    neutrality = 0.5, 
    sentiment = 0.5, 
    label = "Neutral", 
    topic = "General" 
  } = analysis;

  // 2. Helper for the Pointer Color (Politics vs Sentiment)
  const getPointerColor = () => {
    if (isPolitics) {
      if (spectrum < -20) return 'bg-blue-600 shadow-[0_0_15px_rgba(37,99,235,0.6)]'; // Left
      if (spectrum > 20) return 'bg-red-600 shadow-[0_0_15px_rgba(220,38,38,0.6)]';  // Right
      return 'bg-slate-400 shadow-[0_0_15px_rgba(148,163,184,0.6)]';                // Center
    }
    // Sentiment Colors
    if (sentiment > 0.6) return 'bg-green-500 shadow-[0_0_15px_rgba(34,197,94,0.6)]';
    if (sentiment < 0.4) return 'bg-red-500 shadow-[0_0_15_rgba(239,68,68,0.6)]';
    return 'bg-blue-500 shadow-[0_0_15_rgba(59,130,246,0.6)]';
  };

  // 3. Helper for Slider Position
  const calculatePosition = () => {
    if (isPolitics) return ((spectrum + 100) / 200) * 100;
    return sentiment * 100;
  };

  return (
    <div className="fixed inset-0 bg-black/95 backdrop-blur-xl flex items-center justify-center z-[100] p-4 animate-in fade-in zoom-in duration-300">
      <div className="bg-slate-900 border border-slate-700 rounded-3xl max-w-4xl w-full max-h-[90vh] overflow-y-auto p-8 shadow-2xl relative custom-scrollbar">
        
        {/* Close Button */}
        <button onClick={onClose} className="absolute top-6 right-6 text-slate-400 hover:text-white transition-colors text-2xl z-10">✕</button>
        
        {/* Header Section */}
        <div className="mb-8">
          <span className={`px-3 py-1 border rounded-full text-[10px] font-black uppercase tracking-widest ${
            isPolitics ? 'bg-purple-600/20 border-purple-500/30 text-purple-400' : 'bg-blue-600/20 border-blue-500/30 text-blue-400'
          }`}>
            {topic} • BEAST CORE ANALYSIS
          </span>
          <h2 className="text-3xl font-black mt-4 leading-tight text-white tracking-tighter">
            {article.title}
          </h2>
        </div>

        {/* TOP SECTION: Primary Metrics */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 mb-12">
          
          {/* Main Slider: Bias or Sentiment Heatmap */}
          <div className="space-y-6">
            <h4 className="text-xs font-bold text-slate-500 uppercase tracking-widest">
              {isPolitics ? "Aggregate Political Alignment" : "Semantic Sentiment Heatmap"}
            </h4>
            
            <div className="relative pt-8">
              {/* Dynamic Gradient Track */}
              <div className={`h-2 w-full rounded-full flex overflow-hidden p-[1px] bg-slate-800`}>
                <div className={`h-full w-full rounded-full opacity-40 ${
                  isPolitics 
                  ? "bg-gradient-to-r from-blue-600 via-slate-600 to-red-600" 
                  : "bg-gradient-to-r from-red-600 via-yellow-500 to-green-600"
                }`}></div>
              </div>

              {/* Animated Pointer */}
              <div 
                className={`absolute top-6 w-6 h-6 rounded-full border-4 border-slate-900 transition-all duration-1000 ease-out z-20 ${getPointerColor()}`}
                style={{ left: `calc(${calculatePosition()}% - 12px)` }}
              />
              
              <div className="flex justify-between text-[10px] mt-4 text-slate-500 font-black tracking-widest">
                <span>{isPolitics ? "LEFT-WING" : "NEGATIVE"}</span>
                <span className="text-white bg-slate-800 px-3 py-0.5 rounded-full font-mono border border-slate-700 uppercase">
                   {label}
                </span>
                <span>{isPolitics ? "RIGHT-WING" : "POSITIVE"}</span>
              </div>
            </div>
          </div>

          {/* Side Gauges */}
          <div className="grid grid-cols-2 gap-4">
            <div className="p-4 bg-slate-800/30 rounded-2xl border border-slate-700/50">
              <p className="text-[10px] font-bold text-slate-500 uppercase mb-2">Neutrality Score</p>
              <p className="text-2xl font-black text-green-400">{(neutrality * 100).toFixed(0)}%</p>
              <div className="h-1 w-full bg-slate-700 rounded-full mt-3 overflow-hidden">
                <div className="h-full bg-green-500" style={{ width: `${neutrality * 100}%` }}></div>
              </div>
            </div>
            
            <div className="p-4 bg-slate-800/30 rounded-2xl border border-slate-700/50">
              <p className="text-[10px] font-bold text-slate-500 uppercase mb-2">Confidence Level</p>
              <p className="text-2xl font-black text-blue-400">{(sentiment * 100).toFixed(0)}%</p>
              <div className="h-1 w-full bg-slate-700 rounded-full mt-3 overflow-hidden">
                <div className="h-full bg-blue-500" style={{ width: `${sentiment * 100}%` }}></div>
              </div>
            </div>
          </div>
        </div>

        {/* BOTTOM SECTION: SOURCE COMPARISON */}
        <div className="border-t border-slate-800 pt-8">
          <div className="flex justify-between items-center mb-6">
            <h4 className="text-sm font-black text-white uppercase tracking-tighter flex items-center">
              <span className="w-8 h-px bg-blue-500 mr-3"></span>
              Individual Source Breakdown
            </h4>
            <span className="text-[10px] font-mono text-slate-500 uppercase">
              {article.article_count} Nodes Verified
            </span>
          </div>
          
          <div className="space-y-3">
            {(article.sources_data || []).map((source, idx) => (
              <div key={idx} className="group flex items-center justify-between p-4 bg-slate-950/40 rounded-xl border border-slate-800 hover:border-blue-500/30 hover:bg-slate-900/50 transition-all">
                <div className="flex items-center gap-4">
                  <div className="w-10 h-10 rounded-lg bg-slate-800 border border-slate-700 flex items-center justify-center font-black text-sm text-slate-400 group-hover:text-blue-400 transition-colors">
                    {source.name[0]}
                  </div>
                  <div>
                    <p className="font-bold text-sm text-white">{source.name}</p>
                    <p className={`text-[10px] font-mono uppercase font-bold ${
                      source.bias.includes('Left') || source.bias === 'Negative' ? 'text-blue-400' :
                      source.bias.includes('Right') || source.bias === 'Positive' ? 'text-red-400' : 'text-slate-500'
                    }`}>
                      {source.bias}
                    </p>
                  </div>
                </div>
                
                <div className="flex items-center gap-6">
                  <div className="hidden md:flex flex-col items-end gap-1">
                    <span className="text-[9px] text-slate-500 uppercase font-black">Neutrality</span>
                    <div className="w-32 h-1 bg-slate-800 rounded-full overflow-hidden">
                       <div className="h-full bg-blue-500" style={{width: `${(source.neutrality || 0.5) * 100}%`}}></div>
                    </div>
                  </div>
                  <span className="text-xs font-mono font-bold text-white bg-slate-800 px-2 py-1 rounded">
                    {((source.neutrality || 0.5) * 100).toFixed(0)}%
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Engine Status */}
        <div className="mt-8 p-4 bg-slate-950/80 rounded-2xl border border-slate-800/50 flex justify-between items-center">
           <p className="text-[10px] text-slate-500 italic font-mono uppercase tracking-widest">
             // CORE_STATUS: NOMINAL // THREAD_SYNC: COMPLETE
           </p>
           <div className="flex gap-1">
             <div className="w-1 h-1 bg-blue-500 animate-pulse"></div>
             <div className="w-1 h-1 bg-blue-500 animate-pulse delay-75"></div>
             <div className="w-1 h-1 bg-blue-500 animate-pulse delay-150"></div>
           </div>
        </div>
      </div>
    </div>
  );
};

export default AnalysisModal;