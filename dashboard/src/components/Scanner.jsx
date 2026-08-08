import React, { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { CloudArrowUpIcon, DocumentMagnifyingGlassIcon } from '@heroicons/react/24/outline';
import Tesseract from 'tesseract.js';

const Scanner = ({ onUploadStart, onScanComplete }) => {
  const [isScanning, setIsScanning] = useState(false);
  const [progress, setProgress] = useState(0);

  const onDrop = useCallback(async (acceptedFiles) => {
    if (acceptedFiles.length > 0) {
      const file = acceptedFiles[0];
      
      if (onUploadStart) onUploadStart(file);
      setIsScanning(true);
      
      try {
        // --- UPGRADED OCR ENGINE CONFIG ---
        const { data: { text } } = await Tesseract.recognize(file, 'eng', {
          logger: m => {
            if (m.status === 'recognizing text') {
              setProgress(Math.round(m.progress * 100));
            }
          },
          // PSM 3 (Auto) is good, but for newspapers, 
          // we sometimes use PSM 1 (Auto with OSD) 
          // to better detect multi-column layouts.
          tessedit_pageseg_mode: Tesseract.PSM.AUTO_OSD, 
        });

        // Clean the text: remove extra newlines and weird symbols 
        // that often come from newspaper margins
        const cleanedText = text
          .replace(/[\n\r]+/g, ' ') // Flatten newlines
          .replace(/[|\\/_*]/g, '') // Remove OCR "noise"
          .trim();

        if (onScanComplete) onScanComplete(cleanedText);
      } catch (error) {
        console.error("OCR Failure:", error);
      } finally {
        setIsScanning(false);
        setProgress(0);
      }
    }
  }, [onUploadStart, onScanComplete]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'image/*': ['.jpeg', '.jpg', '.png'] },
    multiple: false,
    disabled: isScanning 
  });

  return (
    <div 
      {...getRootProps()} 
      className={`border-2 border-dashed rounded-2xl p-6 text-center transition-all cursor-pointer relative overflow-hidden
        ${isDragActive ? 'border-blue-500 bg-blue-500/10 shadow-inner' : 'border-white/10 bg-slate-900/50 hover:border-blue-500/50'}
        ${isScanning ? 'cursor-wait opacity-80' : ''}`}
    >
      <input {...getInputProps()} />
      
      {isScanning ? (
        <div className="flex flex-col items-center py-4">
          <DocumentMagnifyingGlassIcon className="w-10 h-10 text-blue-500 animate-pulse mb-2" />
          <p className="text-blue-400 font-mono text-xs uppercase tracking-widest">
            Analyzing Layout... {progress}%
          </p>
          <div className="w-full bg-slate-800 h-1 mt-4 rounded-full overflow-hidden">
             <div 
               className="bg-blue-500 h-full transition-all duration-300" 
               style={{ width: `${progress}%` }}
             ></div>
          </div>
        </div>
      ) : (
        <>
          <CloudArrowUpIcon className="w-10 h-10 mx-auto text-slate-500 mb-3" />
          {isDragActive ? (
            <p className="text-blue-500 font-bold text-sm uppercase">Inject Data</p>
          ) : (
            <div>
              <p className="text-slate-300 font-bold text-sm uppercase">Sync Physical Clipping</p>
              <p className="text-slate-500 text-[10px] mt-1 italic uppercase tracking-tighter">
                Drag News Image to Decrypt
              </p>
            </div>
          )}
        </>
      )}
    </div>
  );
};

export default Scanner;