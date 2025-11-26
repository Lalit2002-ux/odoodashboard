import { useState } from 'react';
import { Calendar, Building2, CreditCard, PiggyBank, AlertTriangle } from 'lucide-react';

interface BalanceSheetProps {
  user: { uid: number; password: string };
}

interface BalanceSheetData {
  date: string;
  total_assets: number;
  total_liabilities: number;
  total_equity: number;
  balance_difference: number;
}

export default function BalanceSheet({ user }: BalanceSheetProps) {
  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().split('T')[0]);
  const [data, setData] = useState<BalanceSheetData | null>(null);
  const [loading, setLoading] = useState(false);

  const fetchData = async () => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/balance-sheet', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          selected_date: selectedDate,
          uid: user.uid,
          password: user.password,
        }),
      });
      const result = await response.json();
      setData(result);
    } catch (error) {
      console.error('Error fetching Balance Sheet:', error);
    } finally {
      setLoading(false);
    }
  };

  const formatCurrency = (value: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 2,
    }).format(value);
  };

  const MetricCard = ({
    label,
    value,
    icon: Icon,
    color,
  }: {
    label: string;
    value: number;
    icon: any;
    color: string;
  }) => (
    <div className="bg-white/5 backdrop-blur-sm rounded-xl p-6 border border-white/10 hover:bg-white/10 transition-all duration-300 hover:scale-105 hover:shadow-lg hover:shadow-cyan-500/20">
      <div className="flex items-center justify-between mb-3">
        <span className="text-gray-400 text-sm font-medium">{label}</span>
        <Icon className={`w-5 h-5 ${color}`} />
      </div>
      <div className={`text-2xl font-bold ${color}`}>{formatCurrency(value)}</div>
    </div>
  );

  const calculatePercentage = (value: number, total: number) => {
    if (total === 0) return 0;
    return ((value / total) * 100).toFixed(1);
  };

  return (
    <div className="space-y-6 animate-fadeIn">
      <div className="bg-white/10 backdrop-blur-lg rounded-2xl shadow-2xl p-6 border border-white/20">
        <div className="flex gap-4 items-end">
          <div className="flex-1">
            <label className="block text-sm font-medium text-gray-200 mb-2">Select Date</label>
            <input
              type="date"
              value={selectedDate}
              onChange={(e) => setSelectedDate(e.target.value)}
              className="w-full px-4 py-3 bg-white/5 border border-white/10 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-cyan-500 transition-all duration-300"
            />
          </div>
          <button
            onClick={fetchData}
            disabled={loading}
            className="px-6 py-3 bg-gradient-to-r from-blue-500 to-cyan-500 text-white font-semibold rounded-lg shadow-lg hover:shadow-cyan-500/50 transform hover:scale-105 transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none flex items-center gap-2"
          >
            {loading ? (
              <>
                <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                Loading...
              </>
            ) : (
              <>
                <Calendar className="w-5 h-5" />
                Generate Report
              </>
            )}
          </button>
        </div>
      </div>

      {data && (
        <div className="space-y-6 animate-slideUp">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <MetricCard label="Total Assets" value={data.total_assets} icon={Building2} color="text-blue-400" />
            <MetricCard
              label="Total Liabilities"
              value={data.total_liabilities}
              icon={CreditCard}
              color="text-orange-400"
            />
            <MetricCard label="Total Equity" value={data.total_equity} icon={PiggyBank} color="text-green-400" />
          </div>

          {Math.abs(data.balance_difference) > 0.01 && (
            <div className="bg-yellow-500/10 backdrop-blur-sm rounded-xl p-6 border border-yellow-500/30 animate-pulse">
              <div className="flex items-start gap-3">
                <AlertTriangle className="w-6 h-6 text-yellow-400 flex-shrink-0 mt-1" />
                <div>
                  <h4 className="text-yellow-400 font-semibold mb-1">Balance Difference Detected</h4>
                  <p className="text-gray-300 text-sm mb-2">
                    The accounting equation (Assets = Liabilities + Equity) has a difference of:
                  </p>
                  <p className="text-yellow-400 font-bold text-lg">{formatCurrency(data.balance_difference)}</p>
                </div>
              </div>
            </div>
          )}

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white/5 backdrop-blur-sm rounded-xl p-6 border border-white/10">
              <h3 className="text-xl font-semibold text-white mb-4 flex items-center gap-2">
                <Building2 className="w-5 h-5 text-blue-400" />
                Assets
              </h3>
              <div className="space-y-3">
                <div className="flex justify-between items-center py-3 border-b border-white/5">
                  <span className="text-gray-300">Total Assets</span>
                  <span className="font-bold text-blue-400">{formatCurrency(data.total_assets)}</span>
                </div>
                <div className="h-4 bg-white/5 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-gradient-to-r from-blue-500 to-cyan-500 transition-all duration-1000 ease-out"
                    style={{ width: '100%' }}
                  />
                </div>
              </div>
            </div>

            <div className="bg-white/5 backdrop-blur-sm rounded-xl p-6 border border-white/10">
              <h3 className="text-xl font-semibold text-white mb-4">Liabilities & Equity</h3>
              <div className="space-y-3">
                <div className="flex justify-between items-center py-3 border-b border-white/5">
                  <span className="text-gray-300 flex items-center gap-2">
                    <CreditCard className="w-4 h-4 text-orange-400" />
                    Liabilities
                  </span>
                  <span className="font-bold text-orange-400">{formatCurrency(data.total_liabilities)}</span>
                </div>
                <div className="h-4 bg-white/5 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-gradient-to-r from-orange-500 to-red-500 transition-all duration-1000 ease-out"
                    style={{
                      width: `${calculatePercentage(
                        data.total_liabilities,
                        data.total_liabilities + data.total_equity
                      )}%`,
                    }}
                  />
                </div>

                <div className="flex justify-between items-center py-3 border-b border-white/5 mt-4">
                  <span className="text-gray-300 flex items-center gap-2">
                    <PiggyBank className="w-4 h-4 text-green-400" />
                    Equity
                  </span>
                  <span className="font-bold text-green-400">{formatCurrency(data.total_equity)}</span>
                </div>
                <div className="h-4 bg-white/5 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-gradient-to-r from-green-500 to-emerald-500 transition-all duration-1000 ease-out"
                    style={{
                      width: `${calculatePercentage(data.total_equity, data.total_liabilities + data.total_equity)}%`,
                    }}
                  />
                </div>
              </div>
            </div>
          </div>

          <div className="bg-gradient-to-br from-cyan-500/20 to-blue-500/20 backdrop-blur-sm rounded-xl p-6 border-2 border-cyan-500/50">
            <h3 className="text-xl font-semibold text-white mb-4">Accounting Equation</h3>
            <div className="flex flex-col md:flex-row items-center justify-center gap-4 text-center">
              <div>
                <p className="text-gray-400 text-sm mb-1">Assets</p>
                <p className="text-2xl font-bold text-blue-400">{formatCurrency(data.total_assets)}</p>
              </div>
              <div className="text-2xl font-bold text-white">=</div>
              <div>
                <p className="text-gray-400 text-sm mb-1">Liabilities</p>
                <p className="text-2xl font-bold text-orange-400">{formatCurrency(data.total_liabilities)}</p>
              </div>
              <div className="text-2xl font-bold text-white">+</div>
              <div>
                <p className="text-gray-400 text-sm mb-1">Equity</p>
                <p className="text-2xl font-bold text-green-400">{formatCurrency(data.total_equity)}</p>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
