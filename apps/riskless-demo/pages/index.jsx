import { useState } from 'react';
import Header from '../components/Header';
import RiskDashboard from '../components/RiskDashboard';
import BehaviourTimeline from '../components/BehaviourTimeline';
import EPICReasoning from '../components/EPICReasoning';
import SAGEGovernance from '../components/SAGEGovernance';
import AgentOrchestration from '../components/AgentOrchestration';
import AuditTrail from '../components/AuditTrail';
import demoData from '../data/demo.json';

const SCREENS = [
  RiskDashboard,
  BehaviourTimeline,
  EPICReasoning,
  SAGEGovernance,
  AgentOrchestration,
  AuditTrail,
];

export default function Home() {
  const [step, setStep] = useState(0);
  const Screen = SCREENS[step];

  return (
    <div style={{ minHeight: '100vh', background: '#0a0e1a' }}>
      <Header activeStep={step} onStep={setStep} />
      <main className="p-6 max-w-5xl mx-auto">
        <Screen data={demoData} />

        <div className="flex justify-between mt-6">
          <button
            onClick={() => setStep((s) => Math.max(0, s - 1))}
            disabled={step === 0}
            className="px-4 py-2 rounded text-sm font-mono bg-gray-800 text-gray-300 disabled:opacity-30 hover:bg-gray-700 transition"
          >
            ← Previous
          </button>
          <div className="text-xs text-gray-600 font-mono self-center">
            {step + 1} / {SCREENS.length}
          </div>
          <button
            onClick={() => setStep((s) => Math.min(SCREENS.length - 1, s + 1))}
            disabled={step === SCREENS.length - 1}
            className="px-4 py-2 rounded text-sm font-mono bg-blue-700 text-white disabled:opacity-30 hover:bg-blue-600 transition"
          >
            Next →
          </button>
        </div>
      </main>
    </div>
  );
}
