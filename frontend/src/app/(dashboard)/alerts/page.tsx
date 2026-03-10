"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Bell, Plus, Trash2, Edit, ToggleLeft, ToggleRight, TrendingUp, Volume2, Users, Zap, CheckCircle } from "lucide-react";
import { cn } from "@/lib/utils";

const mockAlerts = [
  { id: "1", type: "price_above", market: "BTC reaches $100K by 2025", target: 0.75, condition: ">", active: true, triggered: false },
  { id: "2", type: "price_below", market: "Fed cuts rates Q1 2025", target: 0.50, condition: "<", active: true, triggered: true },
  { id: "3", type: "volume_spike", market: "Trump wins 2024", target: 1000000, condition: ">", active: true, triggered: false },
  { id: "4", type: "whale", market: "All Markets", target: 50000, condition: ">", active: false, triggered: false },
  { id: "5", type: "arbitrage", market: "All Markets", target: 2.5, condition: ">", active: true, triggered: false },
];

const alertTypes = [
  { value: "price_above", label: "Price Above", icon: TrendingUp },
  { value: "price_below", label: "Price Below", icon: TrendingUp },
  { value: "volume_spike", label: "Volume Spike", icon: Volume2 },
  { value: "whale", label: "Whale Alert", icon: Users },
  { value: "arbitrage", label: "Arbitrage", icon: Zap },
];

export default function AlertsPage() {
  const [alerts, setAlerts] = useState(mockAlerts);
  const [showCreate, setShowCreate] = useState(false);

  const toggleAlert = (id: string) => {
    setAlerts(alerts.map(a => a.id === id ? { ...a, active: !a.active } : a));
  };

  const deleteAlert = (id: string) => {
    setAlerts(alerts.filter(a => a.id !== id));
  };

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Alerts</h1>
          <p className="text-gray-400 text-sm">Manage your market alerts and notifications</p>
        </div>
        <button
          onClick={() => setShowCreate(true)}
          className="flex items-center gap-2 px-4 py-2 bg-accent text-white rounded-lg font-medium hover:bg-accent-hover transition-colors"
        >
          <Plus className="w-4 h-4" />
          Create Alert
        </button>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <div className="flex items-center gap-2 text-gray-400 text-sm">
            <Bell className="w-4 h-4" />
            Total Alerts
          </div>
          <p className="text-2xl font-bold mt-1">{alerts.length}</p>
        </div>
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <div className="flex items-center gap-2 text-gray-400 text-sm">
            <ToggleRight className="w-4 h-4" />
            Active
          </div>
          <p className="text-2xl font-bold mt-1 text-positive">{alerts.filter(a => a.active).length}</p>
        </div>
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <div className="flex items-center gap-2 text-gray-400 text-sm">
            <CheckCircle className="w-4 h-4" />
            Triggered
          </div>
          <p className="text-2xl font-bold mt-1 text-warning">{alerts.filter(a => a.triggered).length}</p>
        </div>
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <div className="flex items-center gap-2 text-gray-400 text-sm">
            <Zap className="w-4 h-4" />
            Free Tier Limit
          </div>
          <p className="text-2xl font-bold mt-1">3/3</p>
        </div>
      </div>

      {/* Alerts List */}
      <div className="bg-terminal-surface border border-terminal-border rounded-lg overflow-hidden">
        <table className="w-full">
          <thead>
            <tr className="text-left text-xs text-gray-400 border-b border-terminal-border bg-terminal-elevated">
              <th className="px-4 py-3 font-medium">Alert</th>
              <th className="px-4 py-3 font-medium">Type</th>
              <th className="px-4 py-3 font-medium">Condition</th>
              <th className="px-4 py-3 font-medium text-center">Status</th>
              <th className="px-4 py-3 font-medium text-center">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-terminal-border">
            {alerts.map((alert, index) => {
              const typeInfo = alertTypes.find(t => t.value === alert.type);
              return (
                <motion.tr
                  key={alert.id}
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: index * 0.05 }}
                  className="hover:bg-terminal-hover transition-colors"
                >
                  <td className="px-4 py-3">
                    <div>
                      <p className="font-medium text-sm">{alert.market}</p>
                    </div>
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-2">
                      {typeInfo && <typeInfo.icon className="w-4 h-4 text-accent" />}
                      <span className="text-sm">{typeInfo?.label || alert.type}</span>
                    </div>
                  </td>
                  <td className="px-4 py-3">
                    <span className="font-mono-numbers text-sm">
                      {alert.condition} {typeof alert.target === "number" && alert.target < 1 ? `${(alert.target * 100).toFixed(0)}%` : alert.target}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-center">
                    <button
                      onClick={() => toggleAlert(alert.id)}
                      className={cn(
                        "p-1 rounded transition-colors",
                        alert.active ? "text-positive" : "text-gray-500"
                      )}
                    >
                      {alert.active ? (
                        <ToggleRight className="w-6 h-6" />
                      ) : (
                        <ToggleLeft className="w-6 h-6" />
                      )}
                    </button>
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex items-center justify-center gap-2">
                      <button className="p-1.5 rounded hover:bg-terminal-border transition-colors">
                        <Edit className="w-4 h-4 text-gray-400" />
                      </button>
                      <button
                        onClick={() => deleteAlert(alert.id)}
                        className="p-1.5 rounded hover:bg-terminal-border transition-colors"
                      >
                        <Trash2 className="w-4 h-4 text-negative" />
                      </button>
                    </div>
                  </td>
                </motion.tr>
              );
            })}
          </tbody>
        </table>
      </div>

      {/* Create Alert Modal */}
      {showCreate && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="bg-terminal-surface border border-terminal-border rounded-lg p-6 w-full max-w-md"
          >
            <h2 className="text-xl font-bold mb-4">Create Alert</h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm text-gray-400 mb-2">Alert Type</label>
                <select className="w-full px-3 py-2 bg-terminal-bg border border-terminal-border rounded-lg">
                  {alertTypes.map(type => (
                    <option key={type.value} value={type.value}>{type.label}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm text-gray-400 mb-2">Market</label>
                <input
                  type="text"
                  placeholder="Search markets..."
                  className="w-full px-3 py-2 bg-terminal-bg border border-terminal-border rounded-lg"
                />
              </div>
              <div>
                <label className="block text-sm text-gray-400 mb-2">Condition</label>
                <div className="flex items-center gap-2">
                  <select className="px-3 py-2 bg-terminal-bg border border-terminal-border rounded-lg">
                    <option value=">">{">"} Greater than</option>
                    <option value="<">{"<"} Less than</option>
                    <option value=">=">{">="} Greater or equal</option>
                  </select>
                  <input
                    type="number"
                    placeholder="Target value"
                    className="flex-1 px-3 py-2 bg-terminal-bg border border-terminal-border rounded-lg"
                  />
                </div>
              </div>
            </div>
            <div className="flex justify-end gap-3 mt-6">
              <button
                onClick={() => setShowCreate(false)}
                className="px-4 py-2 bg-terminal-hover rounded-lg hover:bg-terminal-border transition-colors"
              >
                Cancel
              </button>
              <button className="px-4 py-2 bg-accent text-white rounded-lg hover:bg-accent-hover transition-colors">
                Create
              </button>
            </div>
          </motion.div>
        </div>
      )}
    </div>
  );
}
