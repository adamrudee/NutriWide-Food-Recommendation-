import React, { useState, useEffect } from 'react';
import { 
  Leaf, 
  Moon, 
  Sun, 
  GraduationCap, 
  BookOpen, 
  BarChart2, 
  Home as HomeIcon,
  ClipboardList,
  Lock,
  X,
  KeyRound,
  AlertCircle
} from 'lucide-react';
import Home from './pages/Home';
import Assessment from './pages/Assessment';
import Results from './pages/Results';
import Explanation from './pages/Explanation';
import RulesViewer from './pages/RulesViewer';
import FeedbackSurvey from './pages/FeedbackSurvey';

// Default password for Admin / Lecturer access
const ADMIN_PASSWORD = "admin";

export default function App() {
  const [currentPage, setCurrentPage] = useState('home');
  const [resultsData, setResultsData] = useState(null);
  const [selectedFoodId, setSelectedFoodId] = useState(null);
  
  // Theme state
  const [darkMode, setDarkMode] = useState(() => {
    return localStorage.getItem('nutriwise_theme') === 'dark' ||
      (!('nutriwise_theme' in localStorage) && window.matchMedia('(prefers-color-scheme: dark)').matches);
  });

  // Expert Mode state
  const [expertMode, setExpertMode] = useState(() => {
    return localStorage.getItem('nutriwise_expert') === '1';
  });

  // Password Modal state
  const [showPasswordModal, setShowPasswordModal] = useState(false);
  const [enteredPassword, setEnteredPassword] = useState('');
  const [passwordError, setPasswordError] = useState('');

  useEffect(() => {
    if (darkMode) {
      document.documentElement.classList.add('dark');
      localStorage.setItem('nutriwise_theme', 'dark');
    } else {
      document.documentElement.classList.remove('dark');
      localStorage.setItem('nutriwise_theme', 'light');
    }
  }, [darkMode]);

  const handleExpertButtonClick = () => {
    // If expert mode is already active, clicking toggles it off
    if (expertMode) {
      setExpertMode(false);
      localStorage.setItem('nutriwise_expert', '0');
      // If currently on an expert-only page (rules or feedback), return to home
      if (currentPage === 'feedback' || currentPage === 'rules') {
        setCurrentPage('home');
      }
    } else {
      // Prompt for password
      setEnteredPassword('');
      setPasswordError('');
      setShowPasswordModal(true);
    }
  };

  const handlePasswordSubmit = (e) => {
    e.preventDefault();
    if (enteredPassword === ADMIN_PASSWORD) {
      setExpertMode(true);
      localStorage.setItem('nutriwise_expert', '1');
      setShowPasswordModal(false);
      setPasswordError('');
    } else {
      setPasswordError('Incorrect password. Please try again (Default: admin).');
    }
  };

  const handleAssessmentComplete = (data) => {
    setResultsData(data);
    setCurrentPage('results');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleSelectFood = (foodId) => {
    setSelectedFoodId(foodId);
    setCurrentPage('explanation');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <div className="min-h-screen flex flex-col font-sans">
      {/* Top Navigation Bar */}
      <header className="sticky top-0 z-40 bg-white/90 dark:bg-[#17261c]/90 backdrop-blur-md border-b border-[#d9e6db] dark:border-[#2a3d30]">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setCurrentPage('home')}
              className="flex items-center gap-2 text-left group"
            >
              <div className="w-9 h-9 rounded-xl bg-[#e2f2e8] dark:bg-[#1c3626] text-[#2a7d4f] dark:text-[#5fc58a] flex items-center justify-center font-bold transition-transform group-hover:scale-105">
                <Leaf className="w-5 h-5" />
              </div>
              <div>
                <span className="font-serif font-bold text-lg text-[#17301f] dark:text-[#e6f2e8] block leading-none">
                  NutriWise
                </span>
                <span className="text-[10px] text-[#5a6f60] dark:text-[#9db3a3] font-medium tracking-tight">
                  KBS Decision Support System
                </span>
              </div>
            </button>
          </div>

          {/* Navigation Links */}
          <nav className="flex items-center gap-1 sm:gap-2">
            <button
              onClick={() => setCurrentPage('home')}
              className={`px-3 py-1.5 rounded-xl text-xs font-semibold flex items-center gap-1.5 transition-colors ${
                currentPage === 'home'
                  ? 'bg-[#e2f2e8] dark:bg-[#1c3626] text-[#2a7d4f] dark:text-[#5fc58a]'
                  : 'text-[#5a6f60] dark:text-[#9db3a3] hover:text-[#17301f] dark:hover:text-white'
              }`}
            >
              <HomeIcon className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">Home</span>
            </button>

            <button
              onClick={() => setCurrentPage('assessment')}
              className={`px-3 py-1.5 rounded-xl text-xs font-semibold flex items-center gap-1.5 transition-colors ${
                currentPage === 'assessment'
                  ? 'bg-[#e2f2e8] dark:bg-[#1c3626] text-[#2a7d4f] dark:text-[#5fc58a]'
                  : 'text-[#5a6f60] dark:text-[#9db3a3] hover:text-[#17301f] dark:hover:text-white'
              }`}
            >
              <ClipboardList className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">Assessment</span>
            </button>

            {resultsData && (
              <button
                onClick={() => setCurrentPage('results')}
                className={`px-3 py-1.5 rounded-xl text-xs font-semibold flex items-center gap-1.5 transition-colors ${
                  currentPage === 'results' || currentPage === 'explanation'
                    ? 'bg-[#e2f2e8] dark:bg-[#1c3626] text-[#2a7d4f] dark:text-[#5fc58a]'
                    : 'text-[#5a6f60] dark:text-[#9db3a3] hover:text-[#17301f] dark:hover:text-white'
                }`}
              >
                <span>Results</span>
              </button>
            )}

            {/* Knowledge Base is now restricted to Expert Mode only */}
            {expertMode && (
              <button
                onClick={() => setCurrentPage('rules')}
                className={`px-3 py-1.5 rounded-xl text-xs font-semibold flex items-center gap-1.5 transition-colors ${
                  currentPage === 'rules'
                    ? 'bg-[#2a7d4f] text-white shadow-sm'
                    : 'text-[#2a7d4f] dark:text-[#5fc58a] bg-[#e2f2e8] dark:bg-[#1c3626] hover:bg-[#2a7d4f] hover:text-white'
                }`}
              >
                <BookOpen className="w-3.5 h-3.5" />
                <span className="hidden sm:inline">Knowledge Base</span>
              </button>
            )}

            {/* Admin Analytics is restricted to Expert Mode only */}
            {expertMode && (
              <button
                onClick={() => setCurrentPage('feedback')}
                className={`px-3 py-1.5 rounded-xl text-xs font-semibold flex items-center gap-1.5 transition-colors ${
                  currentPage === 'feedback'
                    ? 'bg-[#2a7d4f] text-white shadow-sm'
                    : 'text-[#2a7d4f] dark:text-[#5fc58a] bg-[#e2f2e8] dark:bg-[#1c3626] hover:bg-[#2a7d4f] hover:text-white'
                }`}
              >
                <BarChart2 className="w-3.5 h-3.5" />
                <span className="hidden sm:inline">Admin Analytics</span>
              </button>
            )}
          </nav>

          {/* Controls: Expert Mode & Dark Theme */}
          <div className="flex items-center gap-2">
            <button
              onClick={handleExpertButtonClick}
              title={expertMode ? "Turn off Expert Mode" : "Admin Login: Access full rule traces, screening funnel, knowledge base, and evaluation dashboard"}
              className={`px-3 py-1.5 rounded-xl text-xs font-semibold flex items-center gap-1.5 border transition-all ${
                expertMode
                  ? 'bg-[#2a7d4f] text-white border-[#2a7d4f] shadow-sm ring-2 ring-[#2a7d4f]/30'
                  : 'bg-white dark:bg-[#17261c] text-[#5a6f60] dark:text-[#9db3a3] border-[#d9e6db] dark:border-[#2a3d30] hover:border-[#2a7d4f]'
              }`}
            >
              {expertMode ? (
                <>
                  <GraduationCap className="w-3.5 h-3.5" />
                  <span>Expert ON</span>
                </>
              ) : (
                <>
                  <Lock className="w-3 h-3 text-[#2a7d4f]" />
                  <span>Expert</span>
                </>
              )}
            </button>

            <button
              onClick={() => setDarkMode(!darkMode)}
              className="p-2 rounded-xl border border-[#d9e6db] dark:border-[#2a3d30] text-[#5a6f60] dark:text-[#9db3a3] hover:bg-[#f5f9f5] dark:hover:bg-[#1c3626] transition-colors"
              title="Toggle color theme"
            >
              {darkMode ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4" />}
            </button>
          </div>
        </div>
      </header>

      {/* Main Content View */}
      <main className="flex-1 px-4 sm:px-6">
        {currentPage === 'home' && (
          <Home onNavigate={setCurrentPage} expertMode={expertMode} onOpenExpertLogin={handleExpertButtonClick} />
        )}
        {currentPage === 'assessment' && (
          <Assessment onComplete={handleAssessmentComplete} />
        )}
        {currentPage === 'results' && (
          <Results 
            resultsData={resultsData} 
            onSelectFood={handleSelectFood}
            onNavigate={setCurrentPage}
            expertMode={expertMode}
          />
        )}
        {currentPage === 'explanation' && (
          <Explanation
            sessionId={resultsData?.session_id}
            foodId={selectedFoodId}
            onBack={() => setCurrentPage('results')}
            expertMode={expertMode}
            onOpenExpertLogin={handleExpertButtonClick}
          />
        )}
        {currentPage === 'rules' && (
          expertMode ? <RulesViewer /> : <Home onNavigate={setCurrentPage} />
        )}
        {currentPage === 'feedback' && (
          <FeedbackSurvey expertMode={expertMode} onNavigate={setCurrentPage} />
        )}
      </main>

      {/* Password Protection Modal for Admin / Expert Mode */}
      {showPasswordModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm animate-fade-in">
          <div className="bg-white dark:bg-[#17261c] rounded-3xl border border-[#d9e6db] dark:border-[#2a3d30] p-6 sm:p-8 max-w-md w-full shadow-2xl relative space-y-5">
            <button
              onClick={() => setShowPasswordModal(false)}
              className="absolute top-5 right-5 text-[#5a6f60] hover:text-black dark:hover:text-white"
            >
              <X className="w-5 h-5" />
            </button>

            <div className="flex items-center gap-3">
              <div className="w-12 h-12 rounded-2xl bg-[#e2f2e8] dark:bg-[#1c3626] text-[#2a7d4f] dark:text-[#5fc58a] flex items-center justify-center">
                <KeyRound className="w-6 h-6" />
              </div>
              <div>
                <h3 className="font-serif font-bold text-lg text-[#17301f] dark:text-[#e6f2e8]">
                  Admin & Expert Access
                </h3>
                <p className="text-xs text-[#5a6f60] dark:text-[#9db3a3]">
                  Enter password to unlock Knowledge Base, Screening Funnel, and Rule Evaluation Traces.
                </p>
              </div>
            </div>

            <form onSubmit={handlePasswordSubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-[#17301f] dark:text-[#e6f2e8] mb-1.5">
                  Password
                </label>
                <input
                  type="password"
                  autoFocus
                  placeholder="Enter admin password…"
                  value={enteredPassword}
                  onChange={(e) => {
                    setEnteredPassword(e.target.value);
                    setPasswordError('');
                  }}
                  className="w-full px-4 py-2.5 rounded-xl border border-[#d9e6db] dark:border-[#2a3d30] bg-[#f5f9f5] dark:bg-[#0f1a13] text-sm focus:outline-none focus:ring-2 focus:ring-[#2a7d4f]"
                />
                {passwordError && (
                  <p className="text-xs text-red-600 dark:text-red-400 mt-1.5 flex items-center gap-1">
                    <AlertCircle className="w-3.5 h-3.5 flex-shrink-0" />
                    <span>{passwordError}</span>
                  </p>
                )}
              </div>

              <div className="p-3 rounded-xl bg-[#f5f9f5] dark:bg-[#0f1a13] text-[11px] text-[#5a6f60] dark:text-[#9db3a3]">
                Default coursework password: <code className="font-mono font-bold text-[#2a7d4f]">admin</code>
              </div>

              <div className="flex gap-2.5 pt-2">
                <button
                  type="button"
                  onClick={() => setShowPasswordModal(false)}
                  className="flex-1 py-2.5 rounded-xl border border-[#d9e6db] dark:border-[#2a3d30] text-xs font-semibold hover:bg-[#f5f9f5]"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="flex-1 py-2.5 rounded-xl bg-[#2a7d4f] hover:bg-[#226941] text-white text-xs font-semibold shadow"
                >
                  Unlock Access
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Footer */}
      <footer className="border-t border-[#d9e6db] dark:border-[#2a3d30] py-6 mt-12 bg-white dark:bg-[#17261c] text-xs text-[#5a6f60] dark:text-[#9db3a3]">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 flex flex-col sm:flex-row items-center justify-between gap-4 text-center sm:text-left">
          <div>
            <p className="font-semibold text-[#17301f] dark:text-[#e6f2e8]">
              NutriWise Knowledge-Based Clinical Nutrition Prototype (ISP543)
            </p>
            <p className="text-[11px] mt-0.5">
              Knowledge Base: 500-Food Master Dataset with 35 Propositional Rules (R01–R35 + DS).
            </p>
          </div>
          <div className="text-[11px]">
            Academic Prototype · Not intended as a substitute for professional medical nutrition therapy.
          </div>
        </div>
      </footer>
    </div>
  );
}
