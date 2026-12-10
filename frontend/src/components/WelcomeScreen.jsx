import { Languages, ScanSearch, Sparkles, Telescope } from 'lucide-react'
import Logo from './Logo.jsx'

export const SUGGESTED_PROMPTS = [
  {
    icon: ScanSearch,
    title: 'Detect Fake News',
    prompt: 'Analyze this article and determine whether it appears Fake or Real.',
    hint: 'Paste the article after this line.',
  },
  {
    icon: Telescope,
    title: 'Explain This News',
    prompt: 'Explain the important claims and identify suspicious statements.',
    hint: 'Claim-by-claim breakdown.',
  },
  {
    icon: Languages,
    title: 'Analyze Bangla News',
    prompt: 'এই সংবাদটি বিশ্লেষণ করে বলো এটি সত্য নাকি ভুয়া।',
    hint: 'বাংলা সংবাদ বিশ্লেষণ।',
    bangla: true,
  },
  {
    icon: Sparkles,
    title: 'Understand AI Evidence',
    prompt: "Show me which words influenced the model's prediction.",
    hint: 'LIME + SHAP evidence.',
  },
]

export default function WelcomeScreen({ onPick }) {
  return (
    <div className="fl-grid-bg flex min-h-full flex-col items-center justify-center px-4 py-12">
      <div className="w-full max-w-3xl text-center">
        <span className="mx-auto mb-6 grid h-14 w-14 place-items-center rounded-2xl border bg-white shadow-card fl-divider dark:bg-navy-900">
          <Logo size={30} />
        </span>

        <h2 className="text-balance text-3xl font-semibold tracking-tight sm:text-4xl">
          See Beyond the Headlines.
        </h2>
        <p className="mx-auto mt-3.5 max-w-xl text-pretty text-[15px] leading-relaxed fl-muted">
          Your intelligent AI companion for analyzing news, detecting misinformation, and understanding what is real.
        </p>

        <div className="mt-9 grid gap-3 text-left sm:grid-cols-2">
          {SUGGESTED_PROMPTS.map(({ icon: Icon, title, prompt, hint, bangla }) => (
            <button
              key={title}
              onClick={() => onPick(prompt)}
              className="group fl-card p-4 text-left transition-all duration-200 hover:-translate-y-0.5 hover:border-electric-400 hover:shadow-lift dark:hover:border-electric-500/50"
            >
              <span className="mb-2.5 inline-grid h-8 w-8 place-items-center rounded-lg bg-electric-50 text-electric-600 transition group-hover:bg-electric-600 group-hover:text-white dark:bg-electric-500/10 dark:text-electric-400">
                <Icon size={16} />
              </span>
              <p className="text-[13.5px] font-semibold">{title}</p>
              <p className={`mt-1 line-clamp-2 text-[12.5px] leading-relaxed fl-muted ${bangla ? 'bn' : ''}`}>{prompt}</p>
              <p className={`mt-1.5 text-[11px] text-electric-600 opacity-0 transition group-hover:opacity-100 dark:text-electric-400 ${bangla ? 'bn' : ''}`}>{hint}</p>
            </button>
          ))}
        </div>

        <p className="mx-auto mt-8 max-w-lg text-[11.5px] leading-relaxed fl-muted">
          FakeLENS.ai classifies text with fine-tuned multilingual transformers and explains those
          predictions with LIME and SHAP. A prediction is a model judgement, not a fact check.
        </p>
      </div>
    </div>
  )
}
