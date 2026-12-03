import React, { useState, useEffect, useRef } from 'react';
import {
  MapPin,
  Clock,
  Phone,
  Mail,
  ExternalLink,
  MessageSquare,
  Send,
  UserCheck,
  Bot,
  X,
} from 'lucide-react';
import {
  CLINIC_INFO,
  PUBLIC_SERVICES,
  WEBSITE_QUICK_ACTIONS,
  getDeterministicWebsiteReply,
} from '../data/clinicData';
import type { ChatMessage } from '../types';

interface WebsiteViewProps {
  onNavigateToPhysician: () => void;
  onTriggerHandoff: () => void;
}

export const WebsiteView: React.FC<WebsiteViewProps> = ({
  onNavigateToPhysician,
  onTriggerHandoff,
}) => {
  const [isChatOpen, setIsChatOpen] = useState(true);
  const [inputValue, setInputValue] = useState('');
  const [handoffActive, setHandoffActive] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: 'web-init',
      sender: 'bot',
      text: 'Dobrodošli u DocMed Niš. Mogu da vam pomognem sa radnim vremenom, javnim cenovnikom, opštim informacijama i zakazivanjem putem SrediMe profila.',
      timestamp: '10:00',
    },
  ]);
  const chatEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, handoffActive]);

  const appendExchange = (
    userText: string,
    botText: string,
    link?: { label: string; url: string },
    triggersHandoff?: boolean
  ) => {
    const now = new Date();
    const ts = `${String(now.getHours()).padStart(2, '0')}:${String(
      now.getMinutes()
    ).padStart(2, '0')}`;

    const userMsg: ChatMessage = {
      id: `web-u-${Date.now()}`,
      sender: 'patient',
      text: userText,
      timestamp: ts,
    };

    const botMsg: ChatMessage = {
      id: `web-b-${Date.now() + 1}`,
      sender: 'bot',
      text: botText,
      timestamp: ts,
      link,
    };

    setMessages((prev) => [...prev, userMsg, botMsg]);

    if (triggersHandoff) {
      setHandoffActive(true);
      onTriggerHandoff();
    }
  };

  const handleQuickAction = (actionId: string) => {
    const action = WEBSITE_QUICK_ACTIONS.find((a) => a.id === actionId);
    if (!action) return;
    appendExchange(
      action.userPrompt,
      action.reply,
      action.link,
      action.triggersHandoff
    );
  };

  const handleSend = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = inputValue.trim();
    if (!trimmed) return;
    const reply = getDeterministicWebsiteReply(trimmed);
    appendExchange(trimmed, reply.text, reply.link, reply.triggersHandoff);
    setInputValue('');
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
      {/* Lightweight Clinic Website Preview */}
      <div className="lg:col-span-7 bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden">
        {/* Browser-like top bar */}
        <div className="bg-slate-50 border-b border-slate-200 px-4 py-2.5 flex items-center justify-between text-xs text-slate-500">
          <div className="flex items-center gap-2">
            <span className="inline-block w-2.5 h-2.5 rounded-full bg-slate-300" />
            <span className="font-mono text-slate-600">docmed.rs</span>
          </div>
          <span className="text-slate-400">Pregled veb stranice ordinacije</span>
        </div>

        <div className="p-6 sm:p-8 space-y-6">
          {/* Clinic Header */}
          <div className="border-b border-slate-100 pb-6">
            <p className="text-xs font-semibold uppercase tracking-wider text-teal-700 mb-1">
              {CLINIC_INFO.specialties}
            </p>
            <h1 className="text-2xl sm:text-3xl font-semibold text-slate-900 tracking-tight">
              {CLINIC_INFO.name}
            </h1>
            <p className="text-slate-600 mt-1.5 text-sm sm:text-base">
              {CLINIC_INFO.physician} — stručna nega stopala, dermatološki tretmani i opšta medicina u Nišu.
            </p>

            <div className="mt-5 flex flex-wrap gap-3">
              <a
                href={CLINIC_INFO.sredimeUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 bg-teal-700 hover:bg-teal-800 text-white text-sm font-medium px-4 py-2.5 rounded-lg transition-colors"
              >
                Zakaži termin na SrediMe
                <ExternalLink className="w-4 h-4" />
              </a>
              <a
                href={`tel:${CLINIC_INFO.phonePrimary.replace(/\s+/g, '')}`}
                className="inline-flex items-center gap-2 bg-white hover:bg-slate-50 text-slate-700 border border-slate-300 text-sm font-medium px-4 py-2.5 rounded-lg transition-colors"
              >
                <Phone className="w-4 h-4 text-teal-700" />
                {CLINIC_INFO.phonePrimary}
              </a>
            </div>
          </div>

          {/* Info Grid: Hours & Location */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-sm">
            <div className="bg-slate-50 border border-slate-200/80 rounded-lg p-4">
              <div className="flex items-center gap-2 font-medium text-slate-900 mb-2">
                <Clock className="w-4 h-4 text-teal-700" />
                Radno vreme
              </div>
              <ul className="space-y-1 text-slate-600">
                {CLINIC_INFO.hours.map((h) => (
                  <li key={h.days} className="flex justify-between gap-2">
                    <span>{h.days}</span>
                    <span className="font-medium text-slate-800">{h.time}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="bg-slate-50 border border-slate-200/80 rounded-lg p-4 space-y-2">
              <div className="flex items-center gap-2 font-medium text-slate-900">
                <MapPin className="w-4 h-4 text-teal-700" />
                Lokacija i kontakt
              </div>
              <p className="text-slate-600">{CLINIC_INFO.address}</p>
              <p className="text-slate-600 flex items-center gap-1.5">
                <Mail className="w-3.5 h-3.5 text-slate-400" />
                {CLINIC_INFO.email}
              </p>
              <p className="text-xs text-slate-500">
                Napomena: {CLINIC_INFO.phoneDirectoryNote}
              </p>
            </div>
          </div>

          {/* Public Service Prices */}
          <div>
            <div className="flex items-center justify-between mb-3">
              <h2 className="text-base font-semibold text-slate-900">
                Izvod iz javnog cenovnika
              </h2>
              <a
                href={CLINIC_INFO.sredimeUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="text-xs font-medium text-teal-700 hover:underline inline-flex items-center gap-1"
              >
                Kompletan cenovnik
                <ExternalLink className="w-3 h-3" />
              </a>
            </div>
            <div className="border border-slate-200 rounded-lg divide-y divide-slate-100">
              {PUBLIC_SERVICES.slice(0, 5).map((service) => (
                <div
                  key={service.name}
                  className="px-4 py-2.5 flex items-center justify-between text-sm"
                >
                  <div>
                    <p className="text-slate-800 font-medium">{service.name}</p>
                    <p className="text-xs text-slate-500">{service.category}</p>
                  </div>
                  <span className="font-semibold text-slate-900 whitespace-nowrap ml-4">
                    {service.price}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Embedded Administrative Assistant */}
      <div className="lg:col-span-5">
        {!isChatOpen ? (
          <button
            type="button"
            onClick={() => setIsChatOpen(true)}
            className="w-full sm:w-auto flex items-center justify-center gap-2 bg-teal-700 hover:bg-teal-800 text-white px-5 py-3 rounded-xl shadow-sm font-medium text-sm transition-colors"
          >
            <MessageSquare className="w-4 h-4" />
            Otvori veb asistenta
          </button>
        ) : (
          <div className="bg-white border border-slate-200 rounded-xl shadow-sm flex flex-col h-[560px]">
            {/* Assistant Header */}
            <div className="px-4 py-3 border-b border-slate-200 bg-slate-50 rounded-t-xl flex items-center justify-between">
              <div className="flex items-center gap-2.5">
                <div className="w-8 h-8 rounded-full bg-teal-100 text-teal-800 flex items-center justify-center">
                  <Bot className="w-4 h-4" />
                </div>
                <div>
                  <h3 className="text-sm font-semibold text-slate-900">
                    DocMed Administrativni Asistent
                  </h3>
                  <p className="text-xs text-slate-500">
                    Informativni odgovor • Bez medicinskih saveta
                  </p>
                </div>
              </div>
              <button
                type="button"
                onClick={() => setIsChatOpen(false)}
                aria-label="Zatvori asistenta"
                className="p-1 text-slate-400 hover:text-slate-600 rounded-md"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-4 space-y-3 bg-slate-50/40">
              {messages.map((msg) => (
                <div
                  key={msg.id}
                  className={`flex flex-col ${
                    msg.sender === 'patient' ? 'items-end' : 'items-start'
                  }`}
                >
                  <div
                    className={`max-w-[85%] rounded-xl px-3.5 py-2.5 text-sm whitespace-pre-line ${
                      msg.sender === 'patient'
                        ? 'bg-teal-700 text-white'
                        : 'bg-white border border-slate-200 text-slate-800'
                    }`}
                  >
                    <p>{msg.text}</p>
                    {msg.link && (
                      <a
                        href={msg.link.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="mt-2 inline-flex items-center gap-1.5 text-xs font-medium text-teal-700 hover:underline bg-teal-50 px-2.5 py-1.5 rounded-md"
                      >
                        {msg.link.label}
                        <ExternalLink className="w-3 h-3" />
                      </a>
                    )}
                  </div>
                  <span className="text-[11px] text-slate-400 mt-1 px-1">
                    {msg.timestamp}
                  </span>
                </div>
              ))}

              {handoffActive && (
                <div className="bg-amber-50 border border-amber-200 rounded-lg p-3 text-xs text-amber-900 flex items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <UserCheck className="w-4 h-4 text-amber-700 shrink-0" />
                    <span>Upit je označen za preuzimanje od strane lekara.</span>
                  </div>
                  <button
                    type="button"
                    onClick={onNavigateToPhysician}
                    className="font-semibold text-amber-800 underline whitespace-nowrap"
                  >
                    Pogled lekara →
                  </button>
                </div>
              )}
              <div ref={chatEndRef} />
            </div>

            {/* Quick Actions */}
            <div className="px-3 py-2 border-t border-slate-100 bg-white flex flex-wrap gap-1.5">
              {WEBSITE_QUICK_ACTIONS.map((action) => (
                <button
                  key={action.id}
                  type="button"
                  onClick={() => handleQuickAction(action.id)}
                  className="text-xs bg-slate-100 hover:bg-slate-200 text-slate-700 px-2.5 py-1.5 rounded-md transition-colors"
                >
                  {action.label}
                </button>
              ))}
            </div>

            {/* Input */}
            <form
              onSubmit={handleSend}
              className="p-3 border-t border-slate-200 bg-white rounded-b-xl flex items-center gap-2"
            >
              <input
                type="text"
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                placeholder="Postavite administrativno pitanje..."
                aria-label="Unesite poruku za veb asistenta"
                className="flex-1 text-sm border border-slate-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-teal-600/30 focus:border-teal-600"
              />
              <button
                type="submit"
                aria-label="Pošalji poruku"
                className="bg-teal-700 hover:bg-teal-800 text-white p-2 rounded-lg transition-colors"
              >
                <Send className="w-4 h-4" />
              </button>
            </form>
          </div>
        )}
      </div>
    </div>
  );
};
