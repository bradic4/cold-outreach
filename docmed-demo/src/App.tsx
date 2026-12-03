import { useState } from 'react';
import { Globe, MessageCircle, Stethoscope, ShieldCheck } from 'lucide-react';
import type { ViewId, ChatMessage } from './types';
import {
  INITIAL_WHATSAPP_MESSAGES,
  WHATSAPP_SCENARIO_STEPS,
} from './data/clinicData';
import { WebsiteView } from './components/WebsiteView';
import { WhatsAppView } from './components/WhatsAppView';
import { PhysicianView } from './components/PhysicianView';

export function App() {
  const [activeView, setActiveView] = useState<ViewId>('website');
  const [waMessages, setWaMessages] = useState<ChatMessage[]>(
    INITIAL_WHATSAPP_MESSAGES
  );
  const [completedSteps, setCompletedSteps] = useState<string[]>([]);
  const [handoffTriggered, setHandoffTriggered] = useState(false);
  const [isHumanTakeover, setIsHumanTakeover] = useState(false);

  const handleRunWhatsAppStep = (stepId: string) => {
    if (completedSteps.includes(stepId)) return;
    const step = WHATSAPP_SCENARIO_STEPS.find((s) => s.id === stepId);
    if (!step) return;

    setWaMessages((prev) => [...prev, step.patientMessage, step.botMessage]);
    setCompletedSteps((prev) => [...prev, stepId]);

    if (step.triggersHandoff) {
      setHandoffTriggered(true);
    }
  };

  const handleResetWhatsApp = () => {
    setWaMessages(INITIAL_WHATSAPP_MESSAGES);
    setCompletedSteps([]);
    setHandoffTriggered(false);
    setIsHumanTakeover(false);
  };

  const handleSendPhysicianReply = (text: string) => {
    const now = new Date();
    const ts = `${String(now.getHours()).padStart(2, '0')}:${String(
      now.getMinutes()
    ).padStart(2, '0')}`;

    setIsHumanTakeover(true);
    setWaMessages((prev) => [
      ...prev,
      {
        id: `doc-${Date.now()}`,
        sender: 'physician',
        text,
        timestamp: ts,
      },
    ]);
  };

  const navItems: { id: ViewId; label: string; icon: typeof Globe }[] = [
    { id: 'website', label: '1. Veb asistent', icon: Globe },
    { id: 'whatsapp', label: '2. WhatsApp simulator', icon: MessageCircle },
    { id: 'physician', label: '3. Pogled lekara', icon: Stethoscope },
  ];

  return (
    <div className="min-h-screen bg-slate-100 text-slate-900 flex flex-col">
      {/* Top Navigation */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-20">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-teal-700 text-white font-semibold flex items-center justify-center text-sm">
              DM
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="font-semibold text-slate-900 text-sm sm:text-base">
                  DocMed Niš — Interaktivna demonstracija
                </span>
                <span className="text-[11px] font-medium bg-slate-100 text-slate-600 border border-slate-200 px-2 py-0.5 rounded-full whitespace-nowrap">
                  Demo koncept
                </span>
              </div>
              <p className="text-xs text-slate-500">
                Administrativni asistent za komunikaciju sa pacijentima
              </p>
            </div>
          </div>

          <nav
            aria-label="Izbor prikaza demonstracije"
            className="flex items-center gap-1.5 bg-slate-100 p-1 rounded-lg overflow-x-auto"
          >
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeView === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => setActiveView(item.id)}
                  className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs sm:text-sm font-medium whitespace-nowrap transition-colors ${
                    isActive
                      ? 'bg-white text-teal-800 shadow-sm'
                      : 'text-slate-600 hover:text-slate-900'
                  }`}
                >
                  <Icon className="w-4 h-4" />
                  {item.label}
                  {item.id === 'physician' && handoffTriggered && !isHumanTakeover && (
                    <span className="w-2 h-2 rounded-full bg-amber-500" />
                  )}
                </button>
              );
            })}
          </nav>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 max-w-6xl w-full mx-auto px-4 sm:px-6 py-6">
        {activeView === 'website' && (
          <WebsiteView
            onTriggerHandoff={() => setHandoffTriggered(true)}
            onNavigateToPhysician={() => setActiveView('physician')}
          />
        )}
        {activeView === 'whatsapp' && (
          <WhatsAppView
            messages={waMessages}
            completedSteps={completedSteps}
            handoffTriggered={handoffTriggered}
            onRunStep={handleRunWhatsAppStep}
            onReset={handleResetWhatsApp}
            onNavigateToPhysician={() => setActiveView('physician')}
          />
        )}
        {activeView === 'physician' && (
          <PhysicianView
            messages={waMessages}
            handoffTriggered={handoffTriggered}
            isHumanTakeover={isHumanTakeover}
            onToggleTakeover={() => setIsHumanTakeover((prev) => !prev)}
            onSendPhysicianReply={handleSendPhysicianReply}
            onBackToWhatsApp={() => setActiveView('whatsapp')}
          />
        )}
      </main>

      {/* Privacy & Scope Footer */}
      <footer className="bg-white border-t border-slate-200 py-3 px-4 sm:px-6">
        <div className="max-w-6xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-2 text-xs text-slate-500">
          <div className="flex items-center gap-1.5">
            <ShieldCheck className="w-4 h-4 text-teal-700 shrink-0" />
            <span>
              Isključivo sintetički demo podaci. Ne prikuplja lične podatke, ne daje medicinske savete i nije povezano sa produkcionim sistemima.
            </span>
          </div>
          <span className="text-slate-400 whitespace-nowrap">
            DocMed Niš • Prezentacioni prototip
          </span>
        </div>
      </footer>
    </div>
  );
}

export default App;
