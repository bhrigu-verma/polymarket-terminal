"use client";

import { motion } from "framer-motion";
import { BarChart3, TrendingUp, PieChart, Activity } from "lucide-react";

export default function AnalyticsPage() {
  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Analytics</h1>
          <p className="text-gray-400 text-sm">Advanced market analytics and insights</p>
        </div>
      </div>

      {/* Coming Soon */}
      <div className="flex items-center justify-center min-h-[400px]">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center"
        >
          <div className="w-20 h-20 mx-auto mb-6 rounded-full bg-accent/10 flex items-center justify-center">
            <BarChart3 className="w-10 h-10 text-accent" />
          </div>
          <h2 className="text-xl font-semibold mb-2">Advanced Analytics Coming Soon</h2>
          <p className="text-gray-400 max-w-md">
            We're building powerful analytics tools including technical indicators,
            sentiment analysis, and AI-powered predictions.
          </p>
          <div className="mt-8 grid grid-cols-1 md:grid-cols-3 gap-4 max-w-2xl">
            <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
              <TrendingUp className="w-6 h-6 text-accent mb-2" />
              <h3 className="font-medium">Technical Indicators</h3>
              <p className="text-xs text-gray-400 mt-1">MA, RSI, Bollinger Bands</p>
            </div>
            <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
              <PieChart className="w-6 h-6 text-accent mb-2" />
              <h3 className="font-medium">Sentiment Analysis</h3>
              <p className="text-xs text-gray-400 mt-1">News & social signals</p>
            </div>
            <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
              <Activity className="w-6 h-6 text-accent mb-2" />
              <h3 className="font-medium">AI Predictions</h3>
              <p className="text-xs text-gray-400 mt-1">Machine learning models</p>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
