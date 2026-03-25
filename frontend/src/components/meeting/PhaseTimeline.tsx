import { Check } from 'lucide-react';
import { MeetingPhase, PHASE_INFO, PhaseDefinition } from '../../types';

const DEFAULT_PHASE_ORDER: string[] = [
  'problem_introduction', 'idea_generation', 'critical_discussion',
  'experiment_design', 'conclusion',
];

interface Props {
  currentPhase: string | null;
  templatePhases?: PhaseDefinition[] | null;
}

export default function PhaseTimeline({ currentPhase, templatePhases }: Props) {
  const phases: { name: string; label: string }[] = templatePhases
    ? templatePhases.map((p) => ({ name: p.name, label: p.label }))
    : DEFAULT_PHASE_ORDER.map((name) => ({
        name,
        label: PHASE_INFO[name as MeetingPhase]?.label || name,
      }));

  const phaseNames = phases.map((p) => p.name);
  const currentIdx = currentPhase === 'completed'
    ? phases.length
    : currentPhase
    ? phaseNames.indexOf(currentPhase)
    : -1;

  return (
    <div>
      <h3 className="text-xs text-gray-500 uppercase tracking-wide mb-3">讨论阶段</h3>
      <div className="relative">
        {phases.map((phase, idx) => {
          const isCurrent = currentPhase === phase.name;
          const isPast = currentIdx > idx;
          const isLast = idx === phases.length - 1;

          return (
            <div key={phase.name} className="relative flex gap-3 pb-4">
              {/* 连接线 */}
              {!isLast && (
                <div
                  className={`absolute left-[11px] top-6 w-0.5 h-full ${
                    isPast
                      ? 'bg-gradient-to-b from-blue-500 to-blue-500/30'
                      : 'bg-gray-800'
                  }`}
                />
              )}

              {/* 圆点 */}
              <div className="relative z-10 shrink-0">
                {isPast ? (
                  <div className="w-6 h-6 rounded-full bg-blue-500/30 border-2 border-blue-500 flex items-center justify-center">
                    <Check size={12} className="text-blue-400" />
                  </div>
                ) : isCurrent ? (
                  <div className="w-6 h-6 rounded-full bg-blue-500 shadow-[0_0_12px_rgba(59,130,246,0.4)] ring-4 ring-blue-500/20 flex items-center justify-center">
                    <div className="w-2 h-2 rounded-full bg-white animate-pulse" />
                  </div>
                ) : (
                  <div className="w-6 h-6 rounded-full bg-gray-800 border-2 border-gray-700" />
                )}
              </div>

              {/* 文字 */}
              <div className="pt-0.5">
                <span className={`text-xs font-medium ${
                  isCurrent ? 'text-blue-300' :
                  isPast ? 'text-gray-500' :
                  'text-gray-600'
                }`}>
                  {phase.label}
                </span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
