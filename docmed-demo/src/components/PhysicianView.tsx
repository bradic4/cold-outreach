import React, { useState, useEffect, useRef } from 'react';
import { Bot, UserCheck, Send, PauseCircle, PlayCircle, ArrowLeft } from 'lucide-react';
import type { ChatMessage } from '../types';

interface PhysicianViewProps {
  messages: ChatMessage[];
  handoffTriggered: boolean;
  isHumanTakeover: boolean;
  onToggleTakeover: () => void;
  onSendPhysicianReply: (text: string) => void;
  onBackToWhatsApp: () => void;
}

const QUICK_PHYSICIAN_REPLIES = [
  'Dobar dan Milice, ovde dr Tatjana. Slobodno možete doći na pregled, samo nemojte nanositi kremu neposredno pre termina.',
  'Hvala na javljanju. Za ovo pitanje je najbolje da se vidimo na kratkom pregledu — termin možete izabrati na SrediMe.',
];

export const PhysicianView: React.FC<PhysicianViewProps> = ({
  messages,
  handoffTriggered,
  isHumanTakeover,
  onToggleTakeover,
  onSendPhysicianReply,
  onBackToWhatsApp,
}) => {
  const [replyText, setReplyText] = useState('');
  const chatEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = replyText.trim();
    if (!trimmed) return;
    onSendPhysicianReply(trimmed);
    setReplyText('');
  };

  return (
    <div className="max-w-4xl mx-auto space-y-4">
      {/* Status Bar */}
      <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-base font-semibold text-slate-900">
              Razgovor sa pacijentom: Milica K. (sintetički primer)
            </h2>
            {handoffTriggered && !isHumanTakeover && (
              <span className="text-xs font-medium bg-amber-100 text-amber-900 px-2 py-0.5 rounded-full whitespace-nowrap">
                Čeka preuzimanje
              </span>
            )}
            {isHumanTakeover && (
              <span className="text-xs font-medium bg-teal-100 text-teal-900 px-2 py-0.5 rounded-full whitespace-nowrap">
                Preuzela dr Tatjana
              </span>
            )}
          </div>
          <p className="text-xs text-slate-500 mt-0.5">
            Jednostavan prikaz za lekara — automatski odgovori su jasno odvojeni od odgovora lekara.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={onToggleTakeover}
            className={`inline-flex items-center gap-1.5 text-sm font-medium px-3.5 py-2 rounded-lg transition-colors ${
              isHumanTakeover
                ? 'bg-slate-100 hover:bg-slate-200 text-slate-800'
                : 'bg-teal-700 hover:bg-teal-800 text-white'
            }`}
          >
            {isHumanTakeover ? (
              <>
                <PlayCircle className="w-4 h-4" />
                Vrati asistentu
              </>
            ) : (
              <>
                <PauseCircle className="w-4 h-4" />
                Preuzmi razgovor
              </>
            )}
          </button>

          <button
            type="button"
            onClick={onBackToWhatsApp}
            className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-700 bg-white border border-slate-300 hover:bg-slate-50 px-3 py-2 rounded-lg transition-colors"
          >
            <ArrowLeft className="w-4 h-4" />
            WhatsApp prikaz
          </button>
        </div>
      </div>

      {/* Conversation Thread */}
      <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden flex flex-col h-[500px]">
        <div className="flex-1 overflow-y-auto p-5 space-y-4 bg-slate-50/50">
          {messages.map((msg) => {
            if (msg.sender === 'system') {
              return (
                <div key={msg.id} className="text-center">
                  <span className="inline-block text-xs text-slate-500 bg-slate-100 px-3 py-1 rounded-full">
                    {msg.text}
                  </span>
                </div>
              );
            }

            const isPatient = msg.sender === 'patient';
            const isBot = msg.sender === 'bot';
            const isPhysician = msg.sender === 'physician';

            return (
              <div
                key={msg.id}
                className={`flex flex-col ${
                  isPatient ? 'items-start' : 'items-end'
                }`}
              >
                <div
                  className={`max-w-[80%] rounded-xl px-4 py-3 text-sm whitespace-pre-line border ${
                    isPatient
                      ? 'bg-white border-slate-200 text-slate-900'
                      : isBot
                      ? 'bg-slate-100 border-slate-200 text-slate-800'
                      : 'bg-teal-700 border-teal-700 text-white'
                  }`}
                >
                  <div className="flex items-center gap-1.5 text-xs font-semibold mb-1">
                    {isPatient && (
                      <span className="text-slate-600">Pacijent (Milica K.)</span>
                    )}
                    {isBot && (
                      <span className="inline-flex items-center gap-1 text-slate-600">
                        <Bot className="w-3.5 h-3.5" />
                        Automatski odgovor
                      </span>
                    )}
                    {isPhysician && (
                      <span className="inline-flex items-center gap-1 text-teal-100">
                        <UserCheck className="w-3.5 h-3.5" />
                        Dr Tatjana Vintonjak (Lekar)
                      </span>
                    )}
                  </div>
                  <p>{msg.text}</p>
                </div>
                <span className="text-[11px] text-slate-400 mt-1 px-1">
                  {msg.timestamp}
                </span>
              </div>
            );
          })}
          <div ref={chatEndRef} />
        </div>

        {/* Physician Reply Area */}
        <div className="border-t border-slate-200 bg-white p-4 space-y-3">
          <div className="flex flex-wrap gap-2">
            {QUICK_PHYSICIAN_REPLIES.map((template, idx) => (
              <button
                key={idx}
                type="button"
                onClick={() => onSendPhysicianReply(template)}
                className="text-xs text-left bg-slate-100 hover:bg-slate-200 text-slate-700 px-3 py-1.5 rounded-md transition-colors"
              >
                Brzi odgovor {idx + 1}
              </button>
            ))}
          </div>

          <form onSubmit={handleSubmit} className="flex items-center gap-2">
            <input
              type="text"
              value={replyText}
              onChange={(e) => setReplyText(e.target.value)}
              placeholder="Napišite odgovor kao Dr Tatjana Vintonjak..."
              aria-label="Odgovor lekara"
              className="flex-1 text-sm border border-slate-300 rounded-lg px-3.5 py-2.5 focus:outline-none focus:ring-2 focus:ring-teal-600/30 focus:border-teal-600"
            />
            <button
              type="submit"
              className="inline-flex items-center gap-1.5 bg-teal-700 hover:bg-teal-800 text-white text-sm font-medium px-4 py-2.5 rounded-lg transition-colors"
            >
              <Send className="w-4 h-4" />
              Pošalji
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};
