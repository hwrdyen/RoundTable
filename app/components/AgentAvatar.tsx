"use client";

import { Heart, Brain, Target } from "lucide-react";

interface AgentAvatarProps {
  agent: string;
}

export default function AgentAvatar({ agent }: AgentAvatarProps) {
  const getAgentConfig = (agentName: string) => {
    switch (agentName) {
      case "Empathy Ellie":
        return {
          icon: Heart,
          bgColor: "bg-empathy-500",
          borderColor: "border-empathy-200",
          textColor: "text-empathy-600",
        };
      case "Dr. Logic":
        return {
          icon: Brain,
          bgColor: "bg-logic-500",
          borderColor: "border-logic-200",
          textColor: "text-logic-600",
        };
      case "Coach Alex":
        return {
          icon: Target,
          bgColor: "bg-coach-500",
          borderColor: "border-coach-200",
          textColor: "text-coach-600",
        };
      default:
        return {
          icon: Brain,
          bgColor: "bg-gray-500",
          borderColor: "border-gray-200",
          textColor: "text-gray-600",
        };
    }
  };

  const config = getAgentConfig(agent);
  const IconComponent = config.icon;

  return (
    <div
      className={`w-8 h-8 ${config.bgColor} rounded-full flex items-center justify-center border-2 ${config.borderColor}`}
    >
      <IconComponent className="w-4 h-4 text-white" />
    </div>
  );
}
