import React, { useEffect, useRef } from 'react';
import {
  AlertTriangle,
  Bot,
  ExternalLink,
  RotateCcw,
  UserCheck,
  ArrowRight,
  CheckCheck,
} from 'lucide-react';
import { WHATSAPP_SCENARIO_STEPS } from '../data/clinicData';
import type { ChatMessage } from '../types';

interface WhatsAppViewProps {
  messages: ChatMessage[];
  completedSteps: string[];
  handoffTriggered: boolean;
  onRunStep: (stepId: string) => void;
  onReset: () => void;
  onNavigateToPhysician: () => void;
}

export const WhatsAppView: React.FC<WhatsAppViewProps> = ({
  messages,
  completedSteps,
  handoffTriggered,
  onRunStep,
  onReset,
  onNavigateToPhysician,
}) => {
  const chatEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);
  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
      {/* Left: Interactive Controls & Simulation Notice */}
      <div className="lg:col-span-5 space-y-4">
        <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 text-sm text-amber-950">
          <div className="flex items-start gap-2.5">
            <AlertTriangle className="w-5 h-5 text-amber-700 shrink-0 mt-0.5" />
            <div>
              <p className="font-semibold">
                SIMULACIJA — nije povezano sa pravim WhatsApp nalogom
              </p>
              <p className="text-xs text-amber-800 mt-1 leading-relaxed">
                Ovaj ekran prikazuje unapred pripremljen, deterministički tok razgovora sa sintetičkim pacijentom (Milica K.). Ne šalje stvarne poruke i ne čuva unete podatke.
              </p>
            </div>
          </div>
        </div>

        <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-semibold text-slate-900">
              Kontrole simulacije
            </h2>
            <button
              type="button"
              onClick={onReset}
              className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-600 hover:text-slate-900 bg-slate-100 hover:bg-slate-200 px-2.5 py-1.5 rounded-md transition-colors"
            >
              <RotateCcw className="w-3.5 h-3.5" />
              Resetuj
            </button>
          </div>

          <p className="text-xs text-slate-600">
            Kliknite na korake ispod redom da biste tokom prezentacije prikazali kako asistent odgovara pacijentu na WhatsApp-u:
          </p>

          <div className="space-y-2">
            {WHATSAPP_SCENARIO_STEPS.map((step) => {
              const isDone = completedSteps.includes(step.id);
              return (
                <button
                  key={step.id}
                  type="button"
                  disabled={isDone}
                  onClick={() => onRunStep(step.id)}
                  className={`w-full text-left px-3.5 py-2.5 rounded-lg border text-sm font-medium transition-colors flex items-center justify-between ${
                    isDone
                      ? 'bg-slate-50 border-slate-200 text-slate-400 cursor-default'
                      : 'bg-white border-slate-300 hover:border-teal-600 hover:bg-teal-50/40 text-slate-800'
                  }`}
                >
                  <span>{step.buttonLabel}</span>
                  {isDone ? (
                    <span className="text-xs text-teal-700 font-semibold whitespace-nowrap shrink-0 ml-2">
                      Prikazano ✓
                    </span>
                  ) : (
                    <ArrowRight className="w-4 h-4 text-slate-400" />
                  )}
                </button>
              );
            })}
          </div>

          {handoffTriggered && (
            <div className="pt-2 border-t border-slate-100">
              <button
                type="button"
                onClick={onNavigateToPhysician}
                className="w-full inline-flex items-center justify-center gap-2 bg-teal-700 hover:bg-teal-800 text-white text-sm font-medium px-4 py-2.5 rounded-lg transition-colors"
              >
                <UserCheck className="w-4 h-4" />
                Pređi na „Pogled lekara“ i preuzmi razgovor
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Right: Realistic WhatsApp Phone Frame */}
      <div className="lg:col-span-7 flex justify-center">
        <div className="w-full max-w-md bg-[#ECE5DD] border border-slate-300 rounded-2xl shadow-md overflow-hidden flex flex-col h-[580px]">
          {/* WhatsApp Header */}
          <div className="bg-[#075E54] text-white px-4 py-3 flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-full bg-teal-100 text-[#075E54] font-semibold flex items-center justify-center text-sm">
                DM
              </div>
              <div>
                <div className="flex items-center gap-2">
                  <span className="font-semibold text-sm">DocMed Niš</span>
                  <span className="text-[10px] uppercase tracking-wider bg-white/20 px-1.5 py-0.5 rounded">
                    Simulacija
                  </span>
                </div>
                <p className="text-[11px] text-teal-100">
                  Administrativni asistent • Sintetički primer
                </p>
              </div>
            </div>
          </div>

          {/* Chat Body */}
          <div className="flex-1 overflow-y-auto p-4 space-y-3">
            {messages.map((msg) => {
              if (msg.sender === 'system') {
                return (
                  <div key={msg.id} className="flex justify-center">
                    <span className="bg-white/80 text-slate-600 text-[11px] px-3 py-1 rounded-full shadow-sm text-center">
                      {msg.text}
                    </span>
                  </div>
                );
              }

              const isPatient = msg.sender === 'patient';
              const isPhysician = msg.sender === 'physician';

              return (
                <div
                  key={msg.id}
                  className={`flex flex-col ${
                    isPatient ? 'items-end' : 'items-start'
                  }`}
                >
                  <div
                    className={`max-w-[85%] rounded-lg px-3 py-2 text-sm shadow-sm whitespace-pre-line ${
                      isPatient
                        ? 'bg-[#DCF8C6] text-slate-900 rounded-tr-none'
                        : 'bg-white text-slate-900 rounded-tl-none'
                    }`}
                  >
                    {!isPatient && (
                      <div className="flex items-center gap-1 text-[11px] font-semibold mb-1 text-teal-800">
                        {isPhysician ? (
                          <>
                            <UserCheck className="w-3 h-3" />
                            <span>Dr Tatjana Vintonjak (Lekar)</span>
                          </>
                        ) : (
                          <>
                            <Bot className="w-3 h-3" />
                            <span>Automatski asistent</span>
                          </>
                        )}
                      </div>
                    )}

                    <p>{msg.text}</p>

                    {msg.link && (
                      <a
                        href={msg.link.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="mt-2 inline-flex items-center gap-1.5 text-xs font-medium text-teal-800 hover:underline bg-teal-50 px-2.5 py-1.5 rounded"
                      >
                        {msg.link.label}
                        <ExternalLink className="w-3 h-3" />
                      </a>
                    )}

                    <div className="flex items-center justify-end gap-1 mt-1 text-[10px] text-slate-500">
                      <span>{msg.timestamp}</span>
                      {isPatient && <CheckCheck className="w-3 h-3 text-sky-600" />}
                    </div>
                  </div>
                </div>
              );
            })}
            <div ref={chatEndRef} />
          </div>

          {/* Disabled / Simulation Footer */}
          <div className="bg-[#F0F0F0] px-3 py-2.5 border-t border-slate-300/70 text-center text-xs text-slate-500">
            Koristite kontrole simulacije za upravljanje razgovorom
          </div>
        </div>
      </div>
    </div>
  );
};
