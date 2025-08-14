"use client";

import { motion } from "framer-motion";
import { Users, MessageCircle } from "lucide-react";

interface ModeSelectorProps {
  mode: "parallel" | "roundtable";
  onModeChange: (mode: "parallel" | "roundtable") => void;
}

export default function ModeSelector({
  mode,
  onModeChange,
}: ModeSelectorProps) {
  return (
    <div className="flex items-center space-x-2 bg-gray-100 rounded-lg p-1">
      <motion.button
        whileHover={{ scale: 1.05 }}
        whileTap={{ scale: 0.95 }}
        onClick={() => onModeChange("parallel")}
        className={`flex items-center space-x-2 px-3 py-2 rounded-md text-sm font-medium transition-colors ${
          mode === "parallel"
            ? "bg-white text-primary-600 shadow-sm"
            : "text-gray-600 hover:text-gray-900"
        }`}
      >
        <Users className="w-4 h-4" />
        <span>Parallel</span>
      </motion.button>

      <motion.button
        whileHover={{ scale: 1.05 }}
        whileTap={{ scale: 0.95 }}
        onClick={() => onModeChange("roundtable")}
        className={`flex items-center space-x-2 px-3 py-2 rounded-md text-sm font-medium transition-colors ${
          mode === "roundtable"
            ? "bg-white text-primary-600 shadow-sm"
            : "text-gray-600 hover:text-gray-900"
        }`}
      >
        <MessageCircle className="w-4 h-4" />
        <span>Roundtable</span>
      </motion.button>
    </div>
  );
}
