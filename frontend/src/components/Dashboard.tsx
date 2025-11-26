import { useState } from 'react';
import { LogOut, TrendingUp, Scale } from 'lucide-react';
import ProfitLoss from './ProfitLoss';
import BalanceSheet from './BalanceSheet';

interface DashboardProps {
  user: { uid: number; username: string; password: string };
  onLogout: () => void;
}

type View = 'pnl' | 'balance';

export default function Dashboard({ user, onLogout }: DashboardProps) {
  const [view, setView] = useState<View>('pnl');

  return (
    <div className="min-h-screen p-4 md:p-8">
      <div className="max-w-7xl mx-auto">
        <header className="mb-8 animate-fadeIn">
          <div className="bg-white/10 backdrop-blur-lg rounded-2xl shadow-2xl p-6 border border-white/20">
            <div className="flex items-center justify-between">
              <div>
                <h1 className="text-3xl font-bold text-white mb-1">Financial Dashboard</h1>
                <p className="text-gray-300">Welcome back, {user.username}</p>
              </div>
              <button
                onClick={onLogout}
                className="flex items-center gap-2 px-4 py-2 bg-red-500/20 hover:bg-red-500/30 text-red-300 rounded-lg transition-all duration-300 border border-red-500/30 hover:border-red-500/50"
              >
                <LogOut className="w-4 h-4" />
                Sign Out
              </button>
            </div>
          </div>
        </header>

        <div className="flex gap-4 mb-6">
          <button
            onClick={() => setView('pnl')}
            className={`flex-1 flex items-center justify-center gap-2 px-6 py-4 rounded-xl font-semibold transition-all duration-300 ${
              view === 'pnl'
                ? 'bg-gradient-to-r from-blue-500 to-cyan-500 text-white shadow-lg shadow-cyan-500/50 transform scale-105'
                : 'bg-white/10 text-gray-300 hover:bg-white/20 border border-white/20'
            }`}
          >
            <TrendingUp className="w-5 h-5" />
            Profit & Loss
          </button>
          <button
            onClick={() => setView('balance')}
            className={`flex-1 flex items-center justify-center gap-2 px-6 py-4 rounded-xl font-semibold transition-all duration-300 ${
              view === 'balance'
                ? 'bg-gradient-to-r from-blue-500 to-cyan-500 text-white shadow-lg shadow-cyan-500/50 transform scale-105'
                : 'bg-white/10 text-gray-300 hover:bg-white/20 border border-white/20'
            }`}
          >
            <Scale className="w-5 h-5" />
            Balance Sheet
          </button>
        </div>

        <div className="transition-all duration-500">
          {view === 'pnl' ? (
            <ProfitLoss user={user} />
          ) : (
            <BalanceSheet user={user} />
          )}
        </div>
      </div>
    </div>
  );
}
