import React from 'react';
import { 
  Leaf, 
  ArrowRight, 
  ShieldCheck, 
  FileText, 
  CheckCircle2, 
  Layers, 
  Scale, 
  AlertTriangle,
  Lock
} from 'lucide-react';

export default function Home({ onNavigate, expertMode, onOpenExpertLogin }) {
  return (
    <div className="space-y-12 max-w-5xl mx-auto py-6">
      {/* Hero Section */}
      <section className="grid md:grid-cols-12 gap-8 items-center bg-white dark:bg-[#17261c] p-8 md:p-12 rounded-3xl border border-[#d9e6db] dark:border-[#2a3d30] shadow-sm">
        <div className="md:col-span-7 space-y-5">
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-[#e2f2e8] dark:bg-[#1c3626] text-[#2a7d4f] dark:text-[#5fc58a] text-xs font-semibold tracking-wide">
            <Leaf className="w-3.5 h-3.5" />
            ISP543 Knowledge-Based Expert System
          </div>
          <h1 className="text-3xl md:text-5xl font-serif font-bold text-[#17301f] dark:text-[#e6f2e8] leading-tight">
            Dietary decisions that show their reasoning.
          </h1>
          <p className="text-[#5a6f60] dark:text-[#9db3a3] text-base md:text-lg leading-relaxed">
            NutriWise screens a verified 500-food master knowledge base against 35 explicit clinical nutrition rules to deliver safe, transparent meal recommendations.
          </p>
          <div className="pt-2 flex flex-wrap gap-4">
            <button
              onClick={() => onNavigate('assessment')}
              className="inline-flex items-center gap-2 bg-[#2a7d4f] hover:bg-[#226941] text-white px-6 py-3.5 rounded-xl font-semibold shadow transition-all hover:scale-[1.02]"
            >
              Start Clinical Assessment
              <ArrowRight className="w-4 h-4" />
            </button>
            {expertMode ? (
              <button
                onClick={() => onNavigate('rules')}
                className="inline-flex items-center gap-2 bg-[#f5f9f5] dark:bg-[#1c3626] hover:bg-[#e2f2e8] text-[#2a7d4f] dark:text-[#5fc58a] px-5 py-3.5 rounded-xl font-semibold border border-[#d9e6db] dark:border-[#2a3d30] transition-colors"
              >
                Browse 35 Rules
              </button>
            ) : (
              <button
                onClick={onOpenExpertLogin}
                className="inline-flex items-center gap-2 bg-[#f5f9f5] dark:bg-[#1c3626] hover:bg-[#e2f2e8] text-[#5a6f60] dark:text-[#9db3a3] px-5 py-3.5 rounded-xl font-semibold border border-[#d9e6db] dark:border-[#2a3d30] transition-colors"
              >
                <Lock className="w-4 h-4 text-[#2a7d4f]" />
                Lecturer / Admin Login
              </button>
            )}
          </div>
        </div>

        {/* Process Card */}
        <div className="md:col-span-5 bg-[#f5f9f5] dark:bg-[#0f1a13] p-6 rounded-2xl border border-[#d9e6db] dark:border-[#2a3d30] space-y-4">
          <h3 className="font-serif font-semibold text-lg text-[#17301f] dark:text-[#e6f2e8] flex items-center gap-2">
            <Layers className="w-4 h-4 text-[#2a7d4f]" />
            Inference Execution Sequence
          </h3>
          <ol className="space-y-3 text-xs md:text-sm text-[#5a6f60] dark:text-[#9db3a3]">
            <li className="flex gap-2.5 items-start">
              <span className="flex-shrink-0 w-5 h-5 rounded-full bg-[#2a7d4f] text-white flex items-center justify-center text-xs font-bold">1</span>
              <span>Calculate BMI & Mifflin-St Jeor TDEE energy estimate.</span>
            </li>
            <li className="flex gap-2.5 items-start">
              <span className="flex-shrink-0 w-5 h-5 rounded-full bg-[#2a7d4f] text-white flex items-center justify-center text-xs font-bold">2</span>
              <span>Activate health-condition rules (Diabetes, Hypertension, Obesity).</span>
            </li>
            <li className="flex gap-2.5 items-start">
              <span className="flex-shrink-0 w-5 h-5 rounded-full bg-[#2a7d4f] text-white flex items-center justify-center text-xs font-bold">3</span>
              <span>Hard filter: dietary tag, cuisine, and meal-type match.</span>
            </li>
            <li className="flex gap-2.5 items-start">
              <span className="flex-shrink-0 w-5 h-5 rounded-full bg-[#2a7d4f] text-white flex items-center justify-center text-xs font-bold">4</span>
              <span>Allergy hard exclusions (Peanut, Dairy, Gluten) & restrictions.</span>
            </li>
            <li className="flex gap-2.5 items-start">
              <span className="flex-shrink-0 w-5 h-5 rounded-full bg-[#2a7d4f] text-white flex items-center justify-center text-xs font-bold">5</span>
              <span>Cap per-meal calories at 35% of daily requirement.</span>
            </li>
            <li className="flex gap-2.5 items-start">
              <span className="flex-shrink-0 w-5 h-5 rounded-full bg-[#2a7d4f] text-white flex items-center justify-center text-xs font-bold">6</span>
              <span>Condition-tailored ranking & dynamic explanation generation.</span>
            </li>
          </ol>
        </div>
      </section>

      {/* Feature Grid */}
      <section className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-white dark:bg-[#17261c] p-6 rounded-2xl border border-[#d9e6db] dark:border-[#2a3d30] space-y-2.5">
          <div className="w-10 h-10 rounded-xl bg-[#e2f2e8] dark:bg-[#1c3626] text-[#2a7d4f] dark:text-[#5fc58a] flex items-center justify-center font-bold">
            <ShieldCheck className="w-5 h-5" />
          </div>
          <h3 className="font-serif font-bold text-base text-[#17301f] dark:text-[#e6f2e8]">Safety-First Rules</h3>
          <p className="text-xs text-[#5a6f60] dark:text-[#9db3a3] leading-relaxed">
            Allergen screening and dietary caps are strict hard filters—never overridden or softened by ranking heuristics.
          </p>
        </div>

        <div className="bg-white dark:bg-[#17261c] p-6 rounded-2xl border border-[#d9e6db] dark:border-[#2a3d30] space-y-2.5">
          <div className="w-10 h-10 rounded-xl bg-[#e2f2e8] dark:bg-[#1c3626] text-[#2a7d4f] dark:text-[#5fc58a] flex items-center justify-center font-bold">
            <Scale className="w-5 h-5" />
          </div>
          <h3 className="font-serif font-bold text-base text-[#17301f] dark:text-[#e6f2e8]">500-Food Dataset</h3>
          <p className="text-xs text-[#5a6f60] dark:text-[#9db3a3] leading-relaxed">
            Loaded from the curated Food Master dataset with multi-nutrient parameters across Malaysian, Chinese, Indian, Italian, and Mexican cuisines.
          </p>
        </div>

        <div className="bg-white dark:bg-[#17261c] p-6 rounded-2xl border border-[#d9e6db] dark:border-[#2a3d30] space-y-2.5">
          <div className="w-10 h-10 rounded-xl bg-[#e2f2e8] dark:bg-[#1c3626] text-[#2a7d4f] dark:text-[#5fc58a] flex items-center justify-center font-bold">
            <FileText className="w-5 h-5" />
          </div>
          <h3 className="font-serif font-bold text-base text-[#17301f] dark:text-[#e6f2e8]">Transparent Logic</h3>
          <p className="text-xs text-[#5a6f60] dark:text-[#9db3a3] leading-relaxed">
            Every dish provides dynamic evidence-based reasoning quoting the exact caloric and nutritional metrics.
          </p>
        </div>

        <div className="bg-white dark:bg-[#17261c] p-6 rounded-2xl border border-[#d9e6db] dark:border-[#2a3d30] space-y-2.5">
          <div className="w-10 h-10 rounded-xl bg-[#e2f2e8] dark:bg-[#1c3626] text-[#2a7d4f] dark:text-[#5fc58a] flex items-center justify-center font-bold">
            <CheckCircle2 className="w-5 h-5" />
          </div>
          <h3 className="font-serif font-bold text-base text-[#17301f] dark:text-[#e6f2e8]">SUS Evaluation</h3>
          <p className="text-xs text-[#5a6f60] dark:text-[#9db3a3] leading-relaxed">
            Includes an academic evaluation system collecting 10-item standard System Usability Scale metrics.
          </p>
        </div>
      </section>

      {/* Prototype Advisory */}
      <section className="bg-[#fff2d3] dark:bg-[#3a2f12] border border-[#f2c35b]/40 rounded-2xl p-5 flex items-start gap-3.5 text-xs md:text-sm text-[#80560a] dark:text-[#f2c35b]">
        <AlertTriangle className="w-5 h-5 flex-shrink-0 mt-0.5" />
        <div>
          <span className="font-bold">Academic Demonstration Prototype (ISP543):</span> Nutritional figures, caloric limits, and allergen classifications derive from a curated synthetic dataset and do not substitute for professional medical or registered dietitian consultation.
        </div>
      </section>
    </div>
  );
}
