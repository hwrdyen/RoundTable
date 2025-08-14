"use client";

import { motion } from "framer-motion";
import { Message } from "../page";
import AgentAvatar from "./AgentAvatar";

interface ChatMessageProps {
  message: Message;
}

export default function ChatMessage({ message }: ChatMessageProps) {
  const isUser = message.type === "user";

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className={`flex ${
        isUser ? "justify-end" : "justify-start"
      } items-end space-x-2`}
    >
      {!isUser && message.agent && <AgentAvatar agent={message.agent} />}

      <div
        className={`flex flex-col ${
          isUser ? "items-end" : "items-start"
        } max-w-xs md:max-w-md lg:max-w-lg`}
      >
        {!isUser && message.agent && (
          <span className="text-xs text-gray-500 mb-1 font-medium">
            {message.agent}
          </span>
        )}

        <div
          className={`chat-bubble ${
            isUser
              ? "user-bubble"
              : `agent-bubble ${
                  message.agent === "Empathy Ellie"
                    ? "bg-empathy-50 border border-empathy-200"
                    : message.agent === "Dr. Logic"
                    ? "bg-logic-50 border border-logic-200"
                    : message.agent === "Coach Alex"
                    ? "bg-coach-50 border border-coach-200"
                    : "bg-gray-50 border border-gray-200"
                }`
          }`}
        >
          <p className="text-sm leading-relaxed whitespace-pre-wrap">
            {message.content}
          </p>
        </div>

        <span className="text-xs text-gray-400 mt-1">
          {message.timestamp.toLocaleTimeString([], {
            hour: "2-digit",
            minute: "2-digit",
          })}
        </span>
      </div>

      {isUser && (
        <div className="w-8 h-8 bg-primary-500 rounded-full flex items-center justify-center">
          <span className="text-white text-sm font-medium">U</span>
        </div>
      )}
    </motion.div>
  );
}
